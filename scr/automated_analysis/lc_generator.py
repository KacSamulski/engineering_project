"""Generator LC: realistyczne trajektorie tygodniowego współczynnika zgonów (Total, obie płcie).

Jednowymiarowa wersja modelu z notebooks/symulacja_wLC.ipynb (tygodniowy Lee-Carter
z ukrytym indeksem szoków, adaptacja Robben & Barigou 2025), skalibrowana na STMF POL
2000-2019, współczynnik Total, obie płcie:

    log m_t = alpha + kappa(t) + lambda_w            <- linia bazowa (+ poziom k)
            + k_t,   k_t = level + G_t + H_t + P_t + u_t

    G - epidemie zimowe w każdym sezonie (amplituda log-normalna, termin z danych),
    H - skoki letnie (upały) z ewentualnym efektem żniw,
    P - pandemia (seria fal jak w ExcessGenerator.create_pandemic), domyślnie p = 0.8,
    u - tło AR(2) z wariancją zależną od pory roku.

Różnice względem notebooka (wszystkie celowe, opisane też w README porównania metod):
  * jedna seria (Total, obie płcie), więc beta = gamma = b = 1, a indeks szoków to
    log-reszta odpornego dopasowania; szum grup wieku znika (jest w u);
  * obserwacja to exp(log m_t) bez losowania zgonów z NB: tło u jest kalibrowane na
    obserwowanych resztach, więc zawiera już szum zliczeń (inaczej liczylibyśmy go dwa razy);
  * kappa jest interpolowana liniowo między środkami lat - w notebooku jest stała w roku,
    co daje skoki bazy 1 stycznia (w grupach 65+ średnio ok. 2%);
  * kappa jest losowana (lokalny trend liniowy od kappa z 2000 r.), a nie wzięta z danych -
    trajektorie mają różne trendy, a nie jeden trend Polski 2000-2019;
  * poziom k (mediana, ok. -0.01) należy do linii bazowej, żeby bez szoków dane leżały
    wokół prawdziwej bazy;
  * sezonowość jest stała (theta = 0): w notebooku zmienność amplitudy wynosi tylko
    ok. ±0.8%, a w jednej serii nie da się jej oddzielić od epidemii;
  * dodany składnik pandemii (kalibracja odbywa się na latach bez COVID).

Prawdziwa linia bazowa NIE zawiera epidemii zimowych G: każda zima ma nadwyżkę
(mediana szczytu ok. 6-9% bazy). To ta sama definicja co w notebooku i w obecnym
generatorze (fale grypy są excessem) - metody, które wliczają typową grypę
w sezonowość, będą tu zawyżać bazę.
"""
from functools import lru_cache
import inspect

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit, minimize
from scipy.special import digamma, gammaln

from scr.automated_analysis.excess_gen import ExcessGenerator
from scr.automated_analysis.monte_carlo_tester import MonteCarloTester
from scr.paths import STMF_CSV

SEX = "b"
AGE = "Total"
CALIBRATION_YEARS = (2000, 2019)

PERIOD = 365.2425 / 7
EPI_THR = 2.0
HEAT_THR = 2.5
EVERY_WINDOW = (13, 45)   # pozycje w sezonie: tydz. 40 ... tydz. 20
SUMMER = (22, 35)
HARVEST_LAGS = 3
VAR_FLOOR = 0.2           # dolne ograniczenie sigma^2(w) jako ułamek średniej wariancji

# Domyślne parametry pandemii - te same co w ExcessGenerator.get_excess
PANDEMIC_DEFAULTS = {
    k: v.default for k, v in inspect.signature(ExcessGenerator.get_excess).parameters.items()
    if k in ("p_pandemic", "min_pandemic_waves", "max_pandemic_waves", "min_gamma_pandemic",
             "max_gamma_pandemic", "min_pandemic_gap", "max_pandemic_gap",
             "min_k", "max_k", "min_theta", "max_theta")
}


#region ===== dane =====
def load_total(sex=SEX, years=None):
    """Oś czasu (Year, Week), zgony, ekspozycja i współczynnik dla Total."""
    df = pd.read_csv(STMF_CSV)
    s = df[df.Sex == sex]
    if years is not None:
        s = s[s.Year.between(*years)]
    s = s.sort_values(["Year", "Week"]).reset_index(drop=True)
    D = s[[AGE]].to_numpy(float)
    rate = s[[AGE + ".1"]].to_numpy(float)
    return s[["Year", "Week"]].copy(), D, D / rate
#endregion


#region ===== tygodniowy Lee-Carter z NB (z notebooka) =====
class WeeklyLC:
    def __init__(self, time, D, E):
        self.D, self.E = D, E
        self.year0 = time.Year.min()
        self.year_idx = (time.Year - self.year0).to_numpy()
        self.week_idx = (time.Week - 1).to_numpy()
        self.nX = D.shape[1]
        self.nY, self.nW = self.year_idx.max() + 1, 53

    def unpack(self, p):
        X, Y, W = self.nX, self.nY, self.nW
        i = np.cumsum([0, X, X - 1, Y - 1, X - 1, W - 1, X])
        return (p[i[0]:i[1]],                  # alpha
                np.r_[1.0, p[i[1]:i[2]]],      # beta
                np.r_[0.0, p[i[2]:i[3]]],      # kappa
                np.r_[1.0, p[i[3]:i[4]]],      # gamma
                np.r_[0.0, p[i[4]:i[5]]],      # lambda
                p[i[5]:i[6]])                  # log phi

    def eta(self, alpha, beta, kappa, gamma, lam, year_idx=None, week_idx=None):
        yi = self.year_idx if year_idx is None else year_idx
        wi = self.week_idx if week_idx is None else week_idx
        return alpha[None, :] + kappa[yi][:, None] * beta[None, :] + lam[wi][:, None] * gamma[None, :]

    def negloglik(self, p, offset, w):
        alpha, beta, kappa, gamma, lam, logphi = self.unpack(p)
        phi = np.exp(logphi)[None, :]
        d = self.D
        m = self.E * np.exp(self.eta(alpha, beta, kappa, gamma, lam) + offset)
        ll = (gammaln(d + phi) - gammaln(phi) - gammaln(d + 1)
              + d * np.log(m) + phi * np.log(phi) - (d + phi) * np.log(m + phi))
        g_eta = w * phi * (d - m) / (m + phi)
        g_phi = w * phi * (digamma(d + phi) - digamma(phi) + np.log(phi) + 1
                           - np.log(m + phi) - (d + phi) / (m + phi))
        kt, lw = kappa[self.year_idx][:, None], lam[self.week_idx][:, None]
        grad = np.r_[g_eta.sum(0),
                     (g_eta * kt).sum(0)[1:],
                     np.bincount(self.year_idx, (g_eta * beta).sum(1), self.nY)[1:],
                     (g_eta * lw).sum(0)[1:],
                     np.bincount(self.week_idx, (g_eta * gamma).sum(1), self.nW)[1:],
                     g_phi.sum(0)]
        return -(w * ll).sum(), -grad

    def fit(self, offset=0.0, w=None, p0=None):
        w = np.ones_like(self.D) if w is None else w
        if p0 is None:
            X, Y, W = self.nX, self.nY, self.nW
            p0 = np.r_[np.log(self.D.sum(0) / self.E.sum(0)), np.ones(X - 1), np.zeros(Y - 1),
                       np.ones(X - 1), np.zeros(W - 1), np.full(X, 5.0)]
        res = minimize(self.negloglik, p0, args=(offset, w), jac=True, method="L-BFGS-B",
                       options={"maxiter": 10000, "maxfun": 20000})
        self.p = res.x
        self.alpha, self.beta, self.kappa, self.gamma, self.lam, logphi = self.unpack(res.x)
        self.phi = np.exp(logphi)
        self.baseline = self.eta(self.alpha, self.beta, self.kappa, self.gamma, self.lam)
        return res


def tukey_weights(R, c=4.685):
    med = np.median(R, axis=0)
    mad = 1.4826 * np.median(np.abs(R - med), axis=0)
    u = (R - med) / (c * mad)
    return np.where(np.abs(u) < 1, (1 - u**2) ** 2, 0.0)


def log_resid(model, D, E):
    return np.log(D / E) - model.baseline


def fit_lc_robust(time, D, E, n_robust=3):
    """Odporny LC (wagi Tukeya). Dla jednej serii indeks szoków k to log-reszta."""
    lc = WeeklyLC(time, D, E)
    lc.fit()
    for _ in range(n_robust):
        lc.fit(w=tukey_weights(log_resid(lc, D, E)), p0=lc.p)
    return lc, log_resid(lc, D, E)[:, 0]
#endregion


#region ===== kalibracja procesów losowych (z notebooka) =====
def llt_filter(dk, s_e, s_eta):
    a, P = dk[0], 10 * dk.var() + 1e-8
    ll = 0.0
    for v_obs in dk[1:]:
        P = P + s_eta**2
        F = P + s_e**2
        v = v_obs - a
        ll += -0.5 * (np.log(2 * np.pi * F) + v**2 / F)
        K = P / F
        a, P = a + K * v, P * (1 - K)
    return ll, a, P


def calibrate_kappa(kappa):
    dk = np.diff(kappa)
    best = min((minimize(lambda x: -llt_filter(dk, *np.exp(x))[0], np.log([dk.std(), dk.std() * r]),
                         method="Nelder-Mead") for r in (0.01, 0.1, 0.5)), key=lambda r: r.fun)
    s_e, s_eta = np.exp(best.x)
    return {"rw_drift": dk.mean(), "rw_sd": dk.std(ddof=1), "llt_s_e": s_e, "llt_s_eta": s_eta,
            "first": kappa[0]}


def season_of(time):
    return np.where(time.Week >= 27, time.Year, time.Year - 1)


def weeks_since_season_start(time):
    return np.where(time.Week >= 27, time.Week - 27, time.Week + 52 - 27)


def asym_gauss(l, s_up, s_down):
    return np.where(l < 0, np.exp(-l**2 / (2 * s_up**2)), np.exp(-l**2 / (2 * s_down**2)))


def harmonics(week):
    w = 2 * np.pi * np.asarray(week) / PERIOD
    return np.column_stack([np.ones_like(w), np.cos(w), np.sin(w)])


def fit_ar(u, order):
    u = u - u.mean()
    c = np.array([u[l:] @ u[:len(u) - l] / len(u) for l in range(order + 1)])
    Rm = np.array([[c[abs(i - j)] for j in range(order)] for i in range(order)])
    a = np.linalg.solve(Rm, c[1:order + 1])
    eps = u[order:] - sum(a[i] * u[order - 1 - i:len(u) - 1 - i] for i in range(order))
    return a, eps


def find_episodes(time, smooth):
    """Wariant 'every' z notebooka: epizod w każdym sezonie (szczyt w tyg. 40-20)."""
    season = season_of(time)
    pos = weeks_since_season_start(time)
    window = (pos >= EVERY_WINDOW[0]) & (pos <= EVERY_WINDOW[1])
    rows, n_seasons = [], 0
    for s in np.unique(season):
        idx = np.where((season == s) & window)[0]
        if len(idx) < 25:
            continue
        n_seasons += 1
        i = idx[np.argmax(smooth[idx])]
        rows.append({"season": s, "peak_idx": i, "peak_pos": pos[i], "A": max(smooth[i], 0.02)})
    return pd.DataFrame(rows), n_seasons


def calibrate_shocks(time, k):
    wk = time.Week.to_numpy()
    level = np.median(k)
    kc = k - level
    mad = 1.4826 * np.median(np.abs(kc))
    smooth = pd.Series(kc).rolling(3, center=True, min_periods=1).mean().to_numpy()

    episodes, n_seasons = find_episodes(time, smooth)
    strong = episodes[episodes.A > EPI_THR * mad]
    lags = np.arange(-8, 13)
    prof = np.mean([kc[i + lags] / kc[i] for i in strong.peak_idx
                    if 0 <= i + lags.min() and i + lags.max() < len(kc)], axis=0)
    (s_up, s_down), _ = curve_fit(asym_gauss, lags, prof, p0=[2, 3], bounds=(0.3, 10))
    t = np.arange(len(k))
    G = sum((e.A * asym_gauss(t - e.peak_idx, s_up, s_down) for e in episodes.itertuples()), np.zeros(len(k)))

    rest = kc - G
    in_summer = (wk >= SUMMER[0]) & (wk <= SUMMER[1])
    spikes = np.where(in_summer & (rest > HEAT_THR * mad))[0]
    harvest = np.minimum([np.mean([rest[i + l] / rest[i] for i in spikes if i + l < len(k)])
                          for l in range(1, HARVEST_LAGS + 1)], 0) if len(spikes) else np.zeros(HARVEST_LAGS)
    H = np.zeros(len(k))
    for i in spikes:
        H[i] += rest[i]
        for l, h in enumerate(harvest, start=1):
            if i + l < len(k):
                H[i + l] += h * rest[i]

    u = kc - G - H
    a2, eps2 = fit_ar(u, 2)
    c_var = np.linalg.lstsq(harmonics(wk[2:]), eps2**2, rcond=None)[0]

    logA = np.log(episodes.A)
    return {
        "level": level,
        "p_epi": len(episodes) / n_seasons,
        "epi_peak_pos": episodes.peak_pos.to_numpy(),
        "epi_peak_pos_strong": strong.peak_pos.to_numpy(),
        "epi_strong_A": EPI_THR * mad,
        "epi_logA": (logA.mean(), logA.std(ddof=1)),
        "s_up": s_up, "s_down": s_down,
        "q_heat": len(spikes) / in_summer.sum(),
        "heat_logA": (np.log(rest[spikes]).mean(), np.log(rest[spikes]).std(ddof=1)) if len(spikes) > 1
        else (np.log(3 * mad), 0.3),
        "harvest": np.array(harvest),
        "ar2": a2, "ar2_var": c_var,
        "u_sd": u.std(),
    }


@lru_cache(maxsize=4)
def calibrate_model(sex=SEX, years=CALIBRATION_YEARS):
    """Kalibracja na STMF (Total, dana płeć, lata kalibracji). Wynik jest zapamiętywany."""
    time, D, E = load_total(sex, years)
    lc, k = fit_lc_robust(time, D, E)
    return {
        "alpha": float(lc.alpha[0]),
        "kappa_fit": lc.kappa.copy(),
        "lam": lc.lam.copy(),
        "kappa": calibrate_kappa(lc.kappa),
        "shocks": calibrate_shocks(time, k),
        "k": k,
        "time": time,
        "rate": (D / E)[:, 0],
        "baseline_fit": lc.baseline[:, 0].copy(),
    }
#endregion


#region ===== symulacja =====
def simulate_kappa(kp, n_years, rng, drift_sd_factor=0.5):
    """Losowa ścieżka kappa: lokalny trend liniowy od kappa z pierwszego roku kalibracji.

    Początkowy dryf ~ N(średni dryf, drift_sd_factor * |średni dryf|), więc trajektorie mają
    różnie nachylone trendy; dalej dryf i poziom błądzą jak w skalibrowanym modelu LLT.
    """
    d = rng.normal(kp["rw_drift"], drift_sd_factor * abs(kp["rw_drift"]))
    path, kap = [kp["first"]], kp["first"]
    for _ in range(n_years - 1):
        kap = kap + d + rng.normal(0, kp["llt_s_e"])
        d = d + rng.normal(0, kp["llt_s_eta"])
        path.append(kap)
    return np.array(path)


def weekly_kappa(kappa, year_idx, week_idx, smooth=True):
    """Kappa w tygodniach: interpolacja liniowa między środkami lat (bez skoków 1 stycznia)."""
    if not smooth:
        return kappa[year_idx]
    t = year_idx + (week_idx + 0.5) / 52.18
    mids = np.arange(len(kappa)) + 0.5
    if len(kappa) == 1:
        return np.full(len(t), kappa[0])
    # liniowa ekstrapolacja na pierwsze i ostatnie pół roku
    xs = np.r_[mids[0] - 1, mids, mids[-1] + 1]
    ys = np.r_[2 * kappa[0] - kappa[1], kappa, 2 * kappa[-1] - kappa[-2]]
    return np.interp(t, xs, ys)


def simulate_background(n, sp, weeks, rng):
    a = sp["ar2"]
    var = harmonics(weeks) @ sp["ar2_var"]
    sig = np.sqrt(np.maximum(var, VAR_FLOOR * sp["ar2_var"][0]))
    burn = np.zeros(202)
    for i in range(2, 202):
        burn[i] = a[0] * burn[i - 1] + a[1] * burn[i - 2] + rng.normal(0, sig.mean())
    u = np.zeros(n + 2)
    u[:2] = burn[-2:]
    eps = rng.normal(0, 1, n) * sig
    for i in range(n):
        u[i + 2] = a[0] * u[i + 1] + a[1] * u[i] + eps[i]
    return u[2:]


def simulate_shocks(time, sp, rng):
    """Epidemie zimowe G (w każdym sezonie) i skoki letnie H, w skali log."""
    n = len(time)
    t = np.arange(n)
    wk = time.Week.to_numpy()
    season = season_of(time)
    pos = weeks_since_season_start(time)

    G = np.zeros(n)
    for s in np.unique(season):
        if rng.random() < sp["p_epi"]:
            start = np.where(season == s)[0][0] - pos[season == s][0]
            A = np.exp(rng.normal(*sp["epi_logA"]))
            positions = sp["epi_peak_pos_strong"] if A > sp["epi_strong_A"] else sp["epi_peak_pos"]
            peak = start + rng.choice(positions)
            G += A * asym_gauss(t - peak, sp["s_up"], sp["s_down"])

    H = np.zeros(n)
    summer = np.where((wk >= SUMMER[0]) & (wk <= SUMMER[1]))[0]
    for i in summer[rng.random(len(summer)) < sp["q_heat"]]:
        A = np.exp(rng.normal(*sp["heat_logA"]))
        H[i] += A
        for l, h in enumerate(sp["harvest"], start=1):
            if i + l < n:
                H[i + l] += h * A
    return G, H


def simulate_trajectory(model, time, rng, pandemic=None, kappa_mode="random", smooth_kappa=True):
    """Jedna trajektoria Total na osi czasu `time` (kolumny Year, Week).

    Zwraca słownik w formacie MonteCarloTester.generate_trajectory (skala współczynnika):
    baseline, excess, noise (log), observed, components, pandemic_period.
    """
    n = len(time)
    year0 = int(time.Year.min())
    year_idx = (time.Year - year0).to_numpy()
    week_idx = (time.Week - 1).to_numpy()
    n_years = int(year_idx.max()) + 1
    sp = model["shocks"]

    if kappa_mode == "fitted":
        kap = model["kappa_fit"]
        if n_years > len(kap):
            raise ValueError("kappa_mode='fitted' działa tylko w latach kalibracji")
    else:
        kap = simulate_kappa(model["kappa"], n_years, rng)
    log_base = (model["alpha"] + weekly_kappa(kap, year_idx, week_idx, smooth_kappa)
                + model["lam"][week_idx] + sp["level"])

    G, H = simulate_shocks(time, sp, rng)

    pand = dict(PANDEMIC_DEFAULTS, **(pandemic or {}))
    pcurve, period = ExcessGenerator(np.ones(n), rng=rng).create_pandemic(
        pand["p_pandemic"], pand["min_pandemic_waves"], pand["max_pandemic_waves"],
        pand["min_gamma_pandemic"], pand["max_gamma_pandemic"],
        pand["min_pandemic_gap"], pand["max_pandemic_gap"],
        pand["min_k"], pand["max_k"], pand["min_theta"], pand["max_theta"])
    P = np.log1p(pcurve)                 # fala o szczycie gamma -> względna nadwyżka gamma

    u = simulate_background(n, sp, time.Week.to_numpy(), rng)

    B = np.exp(log_base)
    shock = G + H + P
    observed = B * np.exp(shock + u)
    return {
        "baseline": B,
        "excess": B * np.expm1(shock),
        "noise": u,
        "observed": observed,
        # Składowe w skali współczynnika (nie sumują się dokładnie do excessu - skala log)
        "components": {"waves": B * np.expm1(G), "spikes": B * np.expm1(H), "pandemic": B * np.expm1(P)},
        "pandemic_period": period,
    }


def stmf_time_axis(n_weeks=None, sex=SEX):
    """Oś czasu ISO z pliku STMF (od 2000 r.); n_weeks ucina ją do zadanej długości."""
    time = load_total(sex)[0]
    if n_weeks is not None:
        if n_weeks > len(time):
            raise ValueError(f"Oś czasu STMF ma tylko {len(time)} tygodni")
        time = time.iloc[:n_weeks].reset_index(drop=True)
    return time
#endregion


class LCMonteCarloTester(MonteCarloTester):
    """MonteCarloTester z generatorem LC zamiast BaselineGenerator + ExcessGenerator.

    Parametry pandemii bierze z egen_gen_kwargs (te same klucze co ExcessGenerator.get_excess),
    pozostałe klucze egen_gen_kwargs, bgen_gen_kwargs i eps_kwargs są ignorowane.
    """

    def __init__(self, n=None, seed=None, kappa_mode="random", smooth_kappa=True,
                 sex=SEX, calibration_years=CALIBRATION_YEARS):
        self.rng = np.random.default_rng(seed)
        self.model = calibrate_model(sex, tuple(calibration_years))
        self.time = stmf_time_axis(n, sex)
        self.kappa_mode = kappa_mode
        self.smooth_kappa = smooth_kappa
        self.results = []
        self.trajectories = []

    def generate_trajectory(self, bgen_gen_kwargs, egen_gen_kwargs, eps_kwargs):
        pandemic = {k: v for k, v in egen_gen_kwargs.items() if k in PANDEMIC_DEFAULTS}
        return simulate_trajectory(self.model, self.time, self.rng, pandemic=pandemic,
                                   kappa_mode=self.kappa_mode, smooth_kappa=self.smooth_kappa)
