"""Syntetyczna tygodniowa śmiertelność ze znaną linią bazową.

Tygodniowy Lee-Carter z ukrytym czynnikiem szoków (wersja v2) - kod modelu przeniesiony
bez zmian z notebooks/symulacja_wLC copy.ipynb (sekcje 2-4 i 8). Opis modelu, kalibracji
i walidacji jest w notebooku.

Użycie:
    model, time, E = calibrate_from_stmf(df)            # kalibracja na danych 2000-2019 (wolne)
    synth = synthetic_dataset(model, time, E, seed=1)    # jedna trajektoria w formacie STMF
"""
import numpy as np
import pandas as pd
from scipy.optimize import minimize, curve_fit
from scipy.special import gammaln, digamma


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
        # pochodne po predyktorze liniowym i po log phi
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
        res = minimize(self.negloglik, p0, args=(offset, w), jac=True, method='L-BFGS-B',
                       options={'maxiter': 10000, 'maxfun': 20000})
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


def shock_index(R):
    U, S, Vt = np.linalg.svd(R, full_matrices=False)
    b = Vt[0] / Vt[0].sum()
    k = R @ b / (b @ b)
    return b, k, S**2 / (S**2).sum()


def fit_lc_with_shocks(time, D, E, n_robust=3):
    lc = WeeklyLC(time, D, E)
    lc.fit()
    for _ in range(n_robust):
        lc.fit(w=tukey_weights(log_resid(lc, D, E)), p0=lc.p)
    b, k, _ = shock_index(log_resid(lc, D, E))
    lc.fit(offset=np.outer(k, b), p0=lc.p)        # druga runda: linia bazowa przy ustalonym b·k
    b, k, share = shock_index(log_resid(lc, D, E))
    return lc, b, k, share

def llt_filter(dk, s_e, s_eta):
    a, P = dk[0], 10 * dk.var() + 1e-8      # rozproszony start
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
                         method='Nelder-Mead') for r in (0.01, 0.1, 0.5)), key=lambda r: r.fun)
    s_e, s_eta = np.exp(best.x)
    _, d_last, P_last = llt_filter(dk, s_e, s_eta)
    return {'rw_drift': dk.mean(), 'rw_sd': dk.std(ddof=1),
            'llt_s_e': s_e, 'llt_s_eta': s_eta, 'llt_d': d_last, 'llt_P': P_last, 'last': kappa[-1]}

PERIOD = 365.2425 / 7
EPI_THR = 2.0
HEAT_THR = 2.5
WINTER = (45, 15)
EVERY_WINDOW = (13, 45)   # pozycje w sezonie: tydz. 40 ... tydz. 20
SUMMER = (22, 35)
HARVEST_LAGS = 3
VAR_FLOOR = 0.2           # dolne ograniczenie sigma^2(w) jako ułamek średniej wariancji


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


def find_episodes(time, kc, smooth, mad, mode):
    wk = time.Week.to_numpy()
    season = season_of(time)
    pos = weeks_since_season_start(time)
    if mode == 'bernoulli':
        window = (wk >= WINTER[0]) | (wk <= WINTER[1])
        min_len = 20
    else:
        window = (pos >= EVERY_WINDOW[0]) & (pos <= EVERY_WINDOW[1])
        min_len = 25
    rows, n_seasons = [], 0
    for s in np.unique(season):
        idx = np.where((season == s) & window)[0]
        if len(idx) < min_len:
            continue
        n_seasons += 1
        i = idx[np.argmax(smooth[idx])]
        if mode == 'every' or smooth[i] > EPI_THR * mad:
            rows.append({'season': s, 'peak_idx': i, 'peak_pos': pos[i], 'A': max(smooth[i], 0.02)})
    return pd.DataFrame(rows), n_seasons


def calibrate_shocks(time, k, mode):
    wk = time.Week.to_numpy()
    level = np.median(k)
    kc = k - level
    mad = 1.4826 * np.median(np.abs(kc))
    smooth = pd.Series(kc).rolling(3, center=True, min_periods=1).mean().to_numpy()

    episodes, n_seasons = find_episodes(time, kc, smooth, mad, mode)
    strong = episodes[episodes.A > EPI_THR * mad]
    lags = np.arange(-8, 13)
    prof = np.mean([kc[i + lags] / kc[i] for i in strong.peak_idx
                    if 0 <= i + lags.min() and i + lags.max() < len(kc)], axis=0)
    (s_up, s_down), _ = curve_fit(asym_gauss, lags, prof, p0=[2, 3], bounds=(0.3, 10))
    t = np.arange(len(k))
    G = sum((e.A * asym_gauss(t - e.peak_idx, s_up, s_down) for e in episodes.itertuples()), np.zeros(len(k)))

    # skoki letnie i efekt żniw
    rest = kc - G
    in_summer = (wk >= SUMMER[0]) & (wk <= SUMMER[1])
    spikes = np.where(in_summer & (rest > HEAT_THR * mad))[0]
    harvest = np.minimum([np.mean([rest[i + l] / rest[i] for i in spikes if i + l < len(k)])
                          for l in range(1, HARVEST_LAGS + 1)], 0)
    H = np.zeros(len(k))
    for i in spikes:
        H[i] += rest[i]
        for l, h in enumerate(harvest, start=1):
            if i + l < len(k):
                H[i + l] += h * rest[i]

    # tło: AR(1) oraz AR(2) z sezonową wariancją
    u = kc - G - H
    a1, eps1 = fit_ar(u, 1)
    a2, eps2 = fit_ar(u, 2)
    c_var = np.linalg.lstsq(harmonics(wk[2:]), eps2**2, rcond=None)[0]

    logA = np.log(episodes.A)
    return {
        'mode': mode, 'level': level,
        'p_epi': len(episodes) / n_seasons,
        'epi_peak_pos': episodes.peak_pos.to_numpy(),
        'epi_peak_pos_strong': strong.peak_pos.to_numpy(),
        'epi_strong_A': EPI_THR * mad,
        'epi_logA': (logA.mean(), logA.std(ddof=1)),
        's_up': s_up, 's_down': s_down,
        'q_heat': len(spikes) / in_summer.sum(),
        'heat_logA': (np.log(rest[spikes]).mean(), np.log(rest[spikes]).std(ddof=1)) if len(spikes) > 1 else (np.log(3 * mad), 0.3),
        'harvest': np.array(harvest),
        'ar1': a1, 'ar1_sigma': eps1.std(),
        'ar2': a2, 'ar2_var': c_var,
        'u_last': u[-2:],
    }, {'G': G, 'H': H, 'u': u, 'episodes': episodes, 'profile': (lags, prof)}

PHI_E_MAX = 0.97


def calibrate_age_and_season(lc, b, k, time, D, E):
    R = log_resid(lc, D, E) - np.outer(k, b)
    years = time.Year.to_numpy()

    # (5) amplituda sezonu per rok
    lam_c = lc.lam - lc.lam.mean()
    S = lam_c[time.Week.to_numpy() - 1][:, None] * lc.gamma[None, :]
    theta = np.array([(S[years == y] * R[years == y]).sum() / (S[years == y] ** 2).sum() for y in np.unique(years)])
    th_phi = np.corrcoef(theta[1:], theta[:-1])[0, 1]
    th_sd = theta.std(ddof=1)
    R = R - np.outer(theta[years - years.min()], np.ones(R.shape[1])) * S

    # v1: roczny szum per grupa wieku
    s_nu = pd.DataFrame(R).groupby(years).mean().std(ddof=1).to_numpy()

    # (2) tygodniowy AR(1) per grupa wieku + korekta dyspersji NB
    r = R - R.mean(0)
    n = len(r)
    c0, c1, c2 = [(r[l:] * r[:n - l]).sum(0) / n for l in range(3)]
    phi_e = np.clip(c2 / c1, 0.0, PHI_E_MAX)
    var_e = c1 / phi_e
    mu = E * np.exp(lc.baseline + np.outer(k, b))
    extra = c0 - var_e - (1 / mu).mean(0)           # nadwyżka ponad Poissona po odjęciu e
    phi_nb = np.where(extra > 1e-6, 1 / np.maximum(extra, 1e-6), 1e6)
    e_last = r[-8:].mean(0)                          # przybliżony stan e na koniec próby

    return {'theta': theta, 'theta_phi': th_phi, 'theta_sd': th_sd,
            's_nu': s_nu,
            'phi_e': phi_e, 'sd_e': np.sqrt(var_e) * np.sqrt(1 - phi_e**2), 'var_e': var_e, 'e_last': e_last,
            'phi_nb_v1': lc.phi, 'phi_nb_v2': phi_nb}

V1 = {'trend': 'rw', 'age_noise': 'annual', 'background': 'ar1', 'epidemics': 'bernoulli', 'seasonality': 'fixed'}
V2 = {'trend': 'llt', 'age_noise': 'ar', 'background': 'ar2_seasonal', 'epidemics': 'every', 'seasonality': 'varying'}


def calibrate_model(time, D, E):
    lc, b, k, _ = fit_lc_with_shocks(time, D, E)
    return {'lc': lc, 'b': b, 'k': k,
            'kappa': calibrate_kappa(lc.kappa),
            'shocks': {'bernoulli': calibrate_shocks(time, k, 'bernoulli')[0],
                       'every': calibrate_shocks(time, k, 'every')[0]},
            'age': calibrate_age_and_season(lc, b, k, time, D, E)}


def simulate_kappa_path(kp, n_years, cfg, rng):
    if cfg['trend'] == 'rw':
        return kp['last'] + np.cumsum(rng.normal(kp['rw_drift'], kp['rw_sd'], n_years))
    d = rng.normal(kp['llt_d'], np.sqrt(kp['llt_P']))     # niepewność bieżącego dryfu
    path, kap = [], kp['last']
    for _ in range(n_years):
        kap = kap + d + rng.normal(0, kp['llt_s_e'])
        d = d + rng.normal(0, kp['llt_s_eta'])
        path.append(kap)
    return np.array(path)


def simulate_background(n, sp, cfg, weeks, rng, init=None):
    u = np.zeros(n + 2)
    if cfg['background'] == 'ar1':
        a, sig = np.r_[sp['ar1'], 0.0], np.full(n, sp['ar1_sigma'])
    else:
        a = sp['ar2']
        var = harmonics(weeks) @ sp['ar2_var']
        sig = np.sqrt(np.maximum(var, VAR_FLOOR * sp['ar2_var'][0]))
    if init is None:   # start ~ stacjonarny: rozbieg 200 tygodni
        burn = np.zeros(202)
        for i in range(2, 202):
            burn[i] = a[0] * burn[i - 1] + a[1] * burn[i - 2] + rng.normal(0, sig.mean())
        u[:2] = burn[-2:]
    else:
        u[:2] = init
    eps = rng.normal(0, 1, n) * sig
    for i in range(n):
        u[i + 2] = a[0] * u[i + 1] + a[1] * u[i] + eps[i]
    return u[2:]


def simulate_k(time, sp, cfg, rng, u_init=None):
    n = len(time)
    t = np.arange(n)
    wk = time.Week.to_numpy()
    season = season_of(time)
    pos = weeks_since_season_start(time)

    G = np.zeros(n)
    for s in np.unique(season):
        if rng.random() < sp['p_epi']:
            start = np.where(season == s)[0][0] - pos[season == s][0]   # indeks tygodnia 27 (może być < 0)
            A = np.exp(rng.normal(*sp['epi_logA']))
            positions = sp['epi_peak_pos_strong'] if A > sp['epi_strong_A'] else sp['epi_peak_pos']
            peak = start + rng.choice(positions)
            G += A * asym_gauss(t - peak, sp['s_up'], sp['s_down'])

    H = np.zeros(n)
    summer = np.where((wk >= SUMMER[0]) & (wk <= SUMMER[1]))[0]
    for i in summer[rng.random(len(summer)) < sp['q_heat']]:
        A = np.exp(rng.normal(*sp['heat_logA']))
        H[i] += A
        for l, h in enumerate(sp['harvest'], start=1):
            if i + l < n:
                H[i + l] += h * A

    u = simulate_background(n, sp, cfg, wk, rng, u_init)
    return sp['level'] + G + H + u


def simulate_age_noise(time, ap, cfg, rng, forecast):
    n, X = len(time), len(ap['phi_e'])
    years = time.Year.to_numpy()
    if cfg['age_noise'] == 'annual':
        uy, inv = np.unique(years, return_inverse=True)
        return rng.normal(0, ap['s_nu'], (len(uy), X))[inv]
    e = np.zeros((n, X))
    prev = ap['e_last'] if forecast else rng.normal(0, np.sqrt(ap['var_e']))
    eps = rng.normal(0, 1, (n, X)) * ap['sd_e']
    for i in range(n):
        prev = ap['phi_e'] * prev + eps[i]
        e[i] = prev
    return e


def simulate_theta(n_years, ap, cfg, rng, forecast):
    if cfg['seasonality'] == 'fixed':
        return np.zeros(n_years)
    phi, sd = ap['theta_phi'], ap['theta_sd']
    prev = ap['theta'][-1] if forecast else rng.normal(0, sd)
    out = []
    for _ in range(n_years):
        prev = phi * prev + rng.normal(0, sd * np.sqrt(1 - phi**2))
        out.append(prev)
    return np.array(out)


def simulate_paths(model, time, E, cfg, n_paths=500, kappa=None, rng=None):
    """Zwraca (zgony [paths, T, X], log-linia bazowa [paths, T, X])."""
    rng = np.random.default_rng() if rng is None else rng
    lc, b, ap = model['lc'], model['b'], model['age']
    sp = model['shocks'][cfg['epidemics']]
    forecast = kappa is None
    year_idx = (time.Year - lc.year0).to_numpy()
    week_idx = (time.Week - 1).to_numpy()
    years_needed = year_idx.max() + 1
    lam_c = lc.lam - lc.lam.mean()
    phi_nb = ap['phi_nb_v2'] if cfg['age_noise'] == 'ar' else ap['phi_nb_v1']
    u_init = sp['u_last'] if (forecast and cfg['background'] == 'ar2_seasonal') else None

    deaths = np.empty((n_paths,) + E.shape)
    baselines = np.empty_like(deaths)
    for p in range(n_paths):
        if forecast:
            kap = np.r_[lc.kappa, simulate_kappa_path(model['kappa'], years_needed - lc.nY, cfg, rng)]
            theta = np.r_[ap['theta'], simulate_theta(years_needed - lc.nY, ap, cfg, rng, True)] \
                if cfg['seasonality'] == 'varying' else np.zeros(years_needed)
        else:
            kap = kappa
            theta = simulate_theta(years_needed, ap, cfg, rng, False)
        base = (lc.eta(lc.alpha, lc.beta, kap, lc.gamma, lc.lam, year_idx, week_idx)
                + theta[year_idx][:, None] * lam_c[week_idx][:, None] * lc.gamma[None, :])
        kk = simulate_k(time, sp, cfg, rng, u_init)
        noise = simulate_age_noise(time, ap, cfg, rng, forecast)
        mu = E * np.exp(base + np.outer(kk, b) + noise)
        deaths[p] = rng.negative_binomial(phi_nb, phi_nb / (phi_nb + mu))
        baselines[p] = base
    return deaths, baselines


#region ===== dane i generator (komórki 3 i 25 notebooka, ze zmiennymi globalnymi jako parametrami) =====
SEX = 'b'
AGES = ['15-64', '65-74', '75-84', '85+']   # 0-14 pomijamy - za mało zgonów (~58 tygodniowo)
YEARS = (2000, 2019)                        # kalibracja bez lat pandemii, jak w pracy


def load_stmf_arrays(df, sex=SEX, ages=AGES, years=YEARS):
    """Z tabeli STMF: (time[Year, Week], zgony D [T, X], ekspozycja E [T, X])."""
    s = df[(df.Sex == sex) & df.Year.between(*years)].sort_values(['Year', 'Week']).reset_index(drop=True)
    D = s[ages].to_numpy(float)                          # zgony (T, X)
    E = D / s[[a + '.1' for a in ages]].to_numpy(float)  # ekspozycja (T, X)
    return s[['Year', 'Week']].copy(), D, E


def calibrate_from_stmf(df, sex=SEX, ages=AGES, years=YEARS):
    """Kalibruje model v2 na danych rzeczywistych. Zwraca (model, time, E)."""
    time, D, E = load_stmf_arrays(df, sex, ages, years)
    return calibrate_model(time, D, E), time, E


def synthetic_dataset(model, time, E, seed=0, n=1, cfg=V2, sex=SEX, ages=AGES):
    """Trajektorie z modelu w formacie STMF + prawdziwa linia bazowa.

    Kolumny: Year, Week, Sex, path, <grupa> (zgony), <grupa>.1 (współczynnik),
    true_baseline_<grupa> (współczynnik z linii bazowej alpha + beta*kappa + gamma*lambda*(1+theta)).
    Dodatkowo 'Total' - suma grup z `ages` (bez 0-14), z linią bazową ważoną ekspozycją.
    """
    r = np.random.default_rng(seed)
    sims, bases = simulate_paths(model, time, E, cfg, n_paths=n, kappa=model['lc'].kappa, rng=r)
    frames = []
    for p in range(n):
        df = time.copy()
        df['Sex'] = sex
        df['path'] = p
        for j, age in enumerate(ages):
            df[age] = sims[p, :, j].astype(int)
            df[age + '.1'] = sims[p, :, j] / E[:, j]
            df['true_baseline_' + age] = np.exp(bases[p, :, j])
        df['Total'] = sims[p].sum(1).astype(int)
        df['Total.1'] = sims[p].sum(1) / E.sum(1)
        df['true_baseline_Total'] = (E * np.exp(bases[p])).sum(1) / E.sum(1)
        frames.append(df)
    return pd.concat(frames, ignore_index=True)
#endregion
