"""Zakładka „Generator trajektorii”: jak powstaje syntetyczna trajektoria - krok po kroku,
na przykładzie jednej trajektorii. Dane i wykresy: scr/app/generator_explainer.py,
opis modelu: notes/generator_model.md, kalibracja: notes/generator_kalibracja.md.
"""
import numpy as np
import pandas as pd
import streamlit as st

from scr.app import generator_explainer as gx
from scr.app.generator_explainer import KIND_LABELS, date_at, iso_week, num, pct, spec
from scr.automated_analysis.calibration import FEATURE_LABELS, PANDEMIC_YEARS, scenario_features, series_features
from scr.automated_analysis.scenarios import DEFAULT_SCENARIO, SCENARIOS
from scr.preprocessing.load import get_series, load_stmf

CALIBRATED = [k for k, s in SCENARIOS.items() if s.calibrated]
N_SIM_FEATURES = 100   # trajektorii do rozkładu cech (jak w calibration.py)


#region ===== dane (cache) ======
@st.cache_data(show_spinner=False)
def trajectory(key, seed, index, pandemic):
    return gx.example_trajectory(key, seed, index, excess={'pandemic': pandemic})


@st.cache_data(show_spinner=False)
def real_series(age):
    return get_series(load_stmf(), 'b', age)


@st.cache_data(show_spinner=False)
def generator_features(key, pandemic):
    return scenario_features(SCENARIOS[key], n_sim=N_SIM_FEATURES, seed=42, pandemic=pandemic)
#endregion


#region ===== drobne pomocnicze ======
def md_table(header, rows):
    lines = ['| ' + ' | '.join(header) + ' |', '|' + '---|' * len(header)]
    lines += ['| ' + ' | '.join(str(c) for c in row) + ' |' for row in rows]
    return '\n'.join(lines)


def mnum(x, fmt='.3g'):
    """Liczba do wzoru LaTeX: przecinek w klamrach, żeby nie dostał odstępu jak znak interpunkcyjny."""
    return num(x, fmt).replace(',', '{,}')


def weeks_fmt(v):
    return num(v, '.0f') if np.ndim(v) == 0 else f"{num(v[0], '.0f')} … {num(v[1], '.0f')}"


FEATURE_FMT = {
    'trend_change': lambda v: pct(v, 1, sign=True),
    'seasonality_amp': lambda v: pct(v, 1),
    'seasonality_peak_week': lambda v: num(v, '.0f'),
    'noise_sigma': lambda v: num(v, '.3f'),
    'noise_phi': lambda v: num(v, '.2f'),
    'episodes_per_year': lambda v: num(v, '.2f'),
    'episode_weeks': lambda v: num(v, '.1f'),
    'episode_peak': lambda v: pct(v, 1, sign=True),
    'episode_peak_max': lambda v: pct(v, 1, sign=True),
    'winter_share': lambda v: pct(v, 0),
    'one_week_share': lambda v: pct(v, 0),
    'mrs_share': lambda v: pct(v, 1),
}


def table_height(n_rows, max_height=None):
    """Wysokość st.dataframe, przy której widać wszystkie wiersze (bez przewijania w tabeli)."""
    height = 35 * (n_rows + 1) + 3
    return height if max_height is None else min(height, max_height)


def feature(key, value):
    return '–' if value is None or not np.isfinite(value) else FEATURE_FMT[key](value)


def _new_seed():
    st.session_state['gen_seed'] = int(np.random.default_rng().integers(0, 1_000_000))
    st.session_state['gen_index'] = 0
#endregion


#region ===== panel boczny ======
# Wartości startowe tylko przez session_state (bez value=/index= w kontrolkach): main.py przepisuje
# klucze gen_* przy każdym przebiegu, żeby ustawienia przetrwały przejście na inną zakładkę,
# a Streamlit ostrzega, gdy kontrolka ma i wartość domyślną, i wartość z session_state.
st.session_state.setdefault('gen_scenario', DEFAULT_SCENARIO)
st.session_state.setdefault('gen_seed', 42)
st.session_state.setdefault('gen_index', 0)

with st.sidebar:
    st.write("Przykładowa trajektoria")
    key = st.selectbox("Scenariusz", CALIBRATED, format_func=lambda k: SCENARIOS[k].label, key='gen_scenario')
    scenario = SCENARIOS[key]
    st.session_state.setdefault(f"gen_{key}_pandemic", scenario.excess['pandemic'])
    pandemic = st.checkbox("Pandemia", key=f"gen_{key}_pandemic",
                           help="Ma własny generator liczb losowych: przełączenie dodaje albo usuwa fale "
                                "pandemii, a reszta trajektorii zostaje bez zmian.")
    seed = int(st.number_input("Seed", min_value=0, max_value=999_999, step=1, key='gen_seed'))
    index = int(st.number_input("Nr trajektorii", min_value=0, max_value=999, step=1, key='gen_index',
                                help="Kolejna trajektoria z tego samego seeda - jak kolejne symulacje "
                                     "w porównywarce."))
    st.button("Losuj inną trajektorię", on_click=_new_seed, width='stretch')
    st.caption(f"To ta sama trajektoria, którą „Porównywarka metod” wygeneruje jako nr {index} przy tym samym "
               f"scenariuszu i seedzie {seed}, pandemii {'włączonej' if pandemic else 'wyłączonej'} "
               f"i pozostałych parametrach generatora domyślnych (n = {scenario.n}).")
#endregion

dark = st.context.theme.type == 'dark'   # kolory wykresów pod motyw (tło ustawia Streamlit)
ex = trajectory(key, seed, index, pandemic)
params = gx.effective_params(ex)
bp, ep = ex['parts']['baseline'], ex['parts']['excess']
b_par, e_par, n_par = params['baseline'], params['excess'], params['noise']
dates, n = ex['dates'], len(ex['b'])
P = bp['period']
events = gx.excess_events(ex)
visible = sorted((e for e in events if e['visible']), key=lambda e: e['t0'])

#region ===== wstęp ======
st.title("Generator syntetycznych trajektorii")
pandemic_note = ', z pandemią' if pandemic else ''
st.plotly_chart(gx.trajectory_figure(ex, dark=dark), width='stretch')
st.caption(f"Syntetyczna trajektoria $y_t$: {scenario.label}{pandemic_note} · seed {seed} · trajektoria nr {index} · "
           f"n = {n} tygodni. Tak wygląda szereg, który dostaje metoda estymacji – niżej rozkładamy go na składowe.")
st.markdown(
    "Porównywarka metod sprawdza, jak dobrze metody odtwarzają linię bazową śmiertelności. Na prawdziwych "
    "danych tego nie zmierzymy, bo prawdziwej linii bazowej nikt nie zna. Dlatego generator składa szereg ze "
    "składowych, które znamy. Metoda dostaje tylko gotowy szereg $y_t$, a jej wynik porównujemy z prawdziwą "
    "bazą $B_t$ i nadwyżką $E_t$.\n\n"
    "Ta strona rozkłada jedną wylosowaną trajektorię na części i pokazuje krok po kroku, jak powstała. "
    "Wszystkie wykresy pochodzą z jednego wywołania generatora – tego samego kodu, którego używa porównywarka. "
    "Scenariusz, seed i numer trajektorii zmienisz w panelu bocznym."
)
st.latex(r"y_t = (B_t + E_t)\,e^{\varepsilon_t}, \qquad B_t = L\,e^{\,T_t + S_t}, \qquad E_t = B_t\,r_t, "
         r"\qquad t = 0, 1, \dots, n-1")
st.markdown(md_table(
    ['Składowa', 'Symbol', 'Co opisuje'],
    [['Poziom', '$L$', 'typowy poziom współczynnika zgonów w grupie (stała scenariusza)'],
     ['[Trend](#trend)', '$T_t$', 'powolna zmiana poziomu w ciągu całego okresu'],
     ['[Sezonowość](#sezonowosc)', '$S_t$', 'typowy cykl roczny: więcej zgonów zimą, mniej latem – co roku taki sam'],
     ['[Nadwyżka](#nadwyzka)', '$r_t$', 'względna nadwyżka ponad bazę: fale zimowe cięższe niż zwykle, skoki latem '
      '(upały) i opcjonalnie pandemia'],
     ['[Szum](#szum)', r'$\varepsilon_t$', 'losowe wahania z tygodnia na tydzień, skorelowane między sąsiednimi '
      'tygodniami (AR(1))']],
))
st.markdown(
    "Parametr scenariusza to stała albo przedział $(lo,\\ hi)$. Przedział oznacza losowanie z rozkładu "
    "jednostajnego **raz na trajektorię**. Dwie trajektorie tego samego scenariusza różnią się więc nie tylko "
    "szumem i nadwyżkami, ale też tempem trendu oraz amplitudą i terminem szczytu sezonowości. Tabele w każdym "
    "kroku pokazują obie rzeczy: zakres ze scenariusza i wartość wylosowaną dla tej trajektorii."
)
with st.expander("Dlaczego tak: baza a nadwyżka, składowe multiplikatywne, oś czasu"):
    st.markdown(
        "**Co jest bazą, a co nadwyżką.** Typowa zima należy do bazy – to sezonowość $S_t$, która co roku "
        "podnosi śmiertelność tak samo. Nadwyżką jest tylko to, co ponad typową zimę: sezon grypy cięższy niż "
        "zwykle, upał, pandemia. Tak samo rozumieją bazę metody estymacji w projekcie.\n\n"
        "**Dlaczego wszystko jest multiplikatywne.** Śmiertelność zmienia się procentowo: zimowy wzrost, fala "
        "grypy czy losowe wahania są proporcjonalne do poziomu. Dlatego trend i sezonowość działają przez "
        "$e^{(\\cdot)}$, nadwyżka jest względna ($E_t = B_t r_t$), a szum mnoży całość. Dzięki temu ten sam "
        "model pasuje do grupy 0–14 lat (poziom ok. 0,0004) i 85+ (ok. 0,17).\n\n"
        f"**Oś czasu.** Generator liczy tygodnie $t = 0, 1, \\dots, n-1$ i nie zna kalendarza. Na wykresach "
        f"$t = 0$ to tydzień {iso_week(dates[0])} – jak początek danych STMF – a $n = {n}$ tygodni sięga do "
        f"{iso_week(dates[-1])} – dokładnie jak dane. Rok ma w generatorze $P = 365{{,}}2425/7 \\approx {mnum(P, '.4g')}$ tygodnia, "
        "więc sezony nie rozjeżdżają się z kalendarzem."
    )
#endregion

#region ===== przykładowa trajektoria ======
st.header("Przykładowa trajektoria i jej składowe", anchor='trajektoria')
st.plotly_chart(gx.decomposition_figure(ex, dark=dark), width='stretch')
err_b, err_e = gx.reconstruction_error(ex)
check = ("co do bitu (maks. różnica 0)" if err_b == 0 and err_e == 0
         else f"z dokładnością do {num(max(err_b, err_e), '.1e')}")
st.caption(
    "Od góry: obserwacja i baza, trend, sezonowość, nadwyżka (fale zimowe, skoki latem i pandemia ułożone jedna "
    "na drugiej) oraz szum. Sezonowość, nadwyżka i szum są pokazane względnie (% poziomu), bo w modelu mnożą bazę. "
    f"Kontrola: składowe z wykresów, złożone ponownie wzorami z góry strony, odtwarzają $B_t$ i $E_t$ z generatora "
    f"{check}."
)
#endregion

#region ===== 1. trend ======
st.header("1. Trend", anchor='trend')
change, kappa, level = bp['trend_change'], bp['curvature'], bp['level']
trend = level * np.exp(bp['log_trend'])
years = (n - 1) / P
annual = (1 + change) ** (1 / years) - 1
st.latex(r"T_t = \ln(1+\Delta)\,x_t \;+\; \kappa\,x_t\,(x_t - 1) \;-\; c, \qquad x_t = \frac{t}{n-1} \in [0, 1]")
st.markdown(
    f"- **$\\Delta$ – zmiana od początku do końca.** Człon z $\\kappa$ znika dla $x = 0$ i $x = 1$, więc "
    f"$e^{{T_{{n-1}} - T_0}} = 1 + \\Delta$ dokładnie. Tutaj $\\Delta$ = {pct(change, 1, sign=True)}: "
    f"trend kończy się na {num(trend[-1], '.4g')}, a zaczyna na {num(trend[0], '.4g')} "
    f"(×{num(trend[-1] / trend[0], '.3f')}), czyli średnio {pct(annual, 2, sign=True)} rocznie.\n"
    f"- **$\\kappa$ – krzywizna.** $x(x-1) \\le 0$ i jest najmniejsze ($-1/4$) w połowie szeregu. Przy "
    f"$\\kappa > 0$ trend w środku leży poniżej linii prostej łączącej jego końce (na skali log), przy "
    f"$\\kappa < 0$ – powyżej. Największe odchylenie to $e^{{-\\kappa/4}} - 1$, tutaj "
    f"{pct(np.exp(-kappa / 4) - 1, 2, sign=True)}.\n"
    f"- **$c$ – średnia** dwóch pierwszych członów. Po jej odjęciu średnia $T_t$ wynosi 0, więc $L$ to średnia "
    f"geometryczna trendu $L e^{{T_t}}$ w całym okresie.\n"
    "- Trend jest gładki: przy wylosowanych $\\Delta$ i $\\kappa$ nie ma w nim przypadkowych zakrętów. Lata "
    "lepsze i gorsze od trendu to w modelu nadwyżka i szum."
)
st.markdown(md_table(
    ['Parametr', 'W kodzie', 'W scenariuszu', 'W tej trajektorii'],
    [['$L$ – poziom', '`level`', spec(b_par['level'], lambda v: num(v, '.4g')), num(level, '.4g')],
     [r'$\Delta$ – zmiana trendu', '`trend_change`', spec(b_par['trend_change'], lambda v: pct(v, 0, sign=True)),
      pct(change, 1, sign=True)],
     [r'$\kappa$ – krzywizna', '`curvature`', spec(b_par['curvature'], lambda v: num(v, '.2f')),
      num(kappa, '.3f')]],
))
st.plotly_chart(gx.trend_figure(ex, dark=dark), width='stretch')
st.caption("Szara linia: ten sam trend bez krzywizny – prosta na skali logarytmicznej przez oba końce. "
           "W grupach wiekowych $\\Delta < 0$, bo współczynniki zgonów spadają. W grupie „ogółem” $\\Delta > 0$: "
           "współczynnik ogółem to średnia ważona strukturą wieku, a populacja się starzeje.")
#endregion

#region ===== 2. sezonowość ======
st.header("2. Sezonowość", anchor='sezonowosc')
amp, peak_week, weight, shift = bp['seasonality_amp'], bp['peak_week'], bp['second_harmonic'], bp['harmonic_shift']
weeks, season, _ = gx.season_profile(ex)
peak_actual, trough_actual = int(weeks[np.argmax(season)]), int(weeks[np.argmin(season)])
mean_factor = float(np.mean(np.exp(bp['log_season'])))
st.latex(r"S_t = A\,\tilde s(\varphi_t), \qquad \varphi_t = \frac{2\pi\,(t + t_1 - p)}{P}, \qquad "
         r"s(\varphi) = \cos\varphi + w\,\cos(2\varphi + \delta)")
st.latex(r"\tilde s = \frac{s - m}{h}, \qquad m = \tfrac12\,(\max s + \min s), \qquad h = \tfrac12\,(\max s - \min s)")
st.markdown(
    f"$t_1 = {bp['start_week']}$ to tydzień roku, od którego zaczyna się szereg, a maksimum i minimum $s$ "
    "liczone są na pełnym cyklu. Dzięki normalizacji $\\tilde s$ zajmuje dokładnie przedział $[-1, 1]$ niezależnie "
    "od $w$ i $\\delta$.\n"
    f"- **$A$ – amplituda** (połowa rozstępu szczyt–dołek na skali log). Czynnik sezonowy $e^{{S_t}}$ zmienia się "
    f"od $e^{{-A}}$ do $e^{{A}}$, tutaj od {num(np.exp(-amp), '.4f')} do {num(np.exp(amp), '.4f')}, czyli "
    f"{pct(np.exp(-amp) - 1, 1, sign=True)} … {pct(np.exp(amp) - 1, 1, sign=True)} względem trendu.\n"
    f"- **$p$ – tydzień szczytu** pierwszej harmonicznej ($\\cos\\varphi = 1$ w tygodniu $p$). Faza jest stała: "
    f"szczyt wypada co roku w tym samym tygodniu.\n"
    f"- **$w$, $\\delta$ – druga harmoniczna** (okres pół roku). Zaostrza zimowy szczyt i spłaszcza letni dołek. "
    f"Przesunięcie $\\delta \\sim U(-0{{,}}5;\\ 0{{,}}5)$ jest stałą w kodzie, nie parametrem scenariusza. Daje "
    f"lekką asymetrię i może przesunąć faktyczny szczyt o najwyżej ok. 1,3 tygodnia względem $p$ (przy $w \\le 0{{,}}4$). "
    f"W tej trajektorii szczyt czynnika sezonowego wypada w tygodniu {peak_actual}, a dołek w tygodniu "
    f"{trough_actual} ($p = {mnum(peak_week, '.2f')}$).\n"
    f"- **Średnia sezonowości nie jest zerem.** Normalizacja wyrównuje szczyt i dołek, a nie średnią. Gdy $w > 0$, "
    f"szczyt zimowy jest węższy niż letni dołek, więc średni czynnik sezonowy jest mniejszy od 1: tutaj "
    f"{num(mean_factor, '.4f')} ({pct(mean_factor - 1, 2, sign=True)}). Trend $L e^{{T_t}}$ to więc środek "
    "sezonowego wahania, a nie średnia roczna bazy. Przy $w \\in [0{{,}}1;\\ 0{{,}}4]$ i $\\delta$ z jego zakresu "
    "średnia $\\tilde s$ w roku wynosi od −0,33 do −0,09, więc baza leży średnio o ok. $0{{,}}1A$–$0{{,}}3A$ "
    "poniżej trendu."
)
st.markdown(md_table(
    ['Parametr', 'W kodzie', 'W scenariuszu', 'W tej trajektorii'],
    [['$A$ – amplituda', '`seasonality_amp`', spec(b_par['seasonality_amp'], lambda v: num(v, '.3f')),
      num(amp, '.4f')],
     ['$p$ – tydzień szczytu', '`peak_week`', spec(b_par['peak_week'], lambda v: num(v, '.0f')),
      num(peak_week, '.2f')],
     ['$w$ – waga 2. harmonicznej', '`second_harmonic`', spec(b_par['second_harmonic'], lambda v: num(v, '.2f')),
      num(weight, '.3f')],
     [r'$\delta$ – przesunięcie 2. harmonicznej', '(stała w kodzie)', '−0,5 … 0,5', num(shift, '.3f')]],
))
if np.min(b_par['peak_week']) <= 0:
    st.caption("Tydzień $p \\le 0$ w scenariuszu oznacza grudzień poprzedniego roku (np. −3 to tydzień 49).")
col1, col2 = st.columns([2, 3])
with col1:
    st.plotly_chart(gx.season_profile_figure(ex, dark=dark), width='stretch')
    st.caption("Profil w pierwszym roku szeregu – w kolejnych latach jest taki sam. Szara linia: sama pierwsza "
               "harmoniczna o tej samej amplitudzie i tym samym $p$.")
with col2:
    st.plotly_chart(gx.baseline_figure(ex, dark=dark), width='stretch')
    st.caption("Linia bazowa $B_t = L e^{T_t + S_t}$ – trend razy czynnik sezonowy. Przybliż wykres, żeby zobaczyć "
               "kształt pojedynczego roku.")
#endregion

#region ===== 3. nadwyżka ======
st.header("3. Nadwyżka", anchor='nadwyzka')
st.markdown(
    "Nadwyżka jest **względna**: $r_t = 0{,}2$ oznacza +20% ponad bazę w tygodniu $t$. W jednostkach "
    "współczynnika zgonów $E_t = B_t\\,r_t$, więc ta sama fala daje więcej zgonów tam, gdzie baza jest wyższa "
    "(zimą, przy wyższym poziomie). Wszystkie trzy składniki są nieujemne i się sumują:"
)
st.latex(r"r_t = r^{\mathrm{zima}}_t + r^{\mathrm{lato}}_t + r^{\mathrm{pand}}_t")
st.subheader("Kształt fali")
st.latex(r"g(x;\,k,\theta) = \left(\frac{x}{(k-1)\,\theta}\right)^{k-1} e^{\,(k-1) - x/\theta}"
         r"\quad \text{dla } x = t - t_0 > 0, \qquad g = 0 \text{ dla } x \le 0")
st.markdown(
    "To gęstość rozkładu gamma przeskalowana tak, że szczyt wynosi 1. Fala o wysokości $\\gamma$ to $\\gamma\\,g$, "
    "a jej szczyt wypada po $(k-1)\\,\\theta$ tygodniach od startu $t_0$. Parametr $\\theta$ rozciąga falę w czasie, "
    "a większe $k$ daje falę bardziej symetryczną (skośność rozkładu gamma to $2/\\sqrt{k}$). Generator liczy $g$ "
    "tylko w pełnych tygodniach, a start $t_0$ bywa ułamkowy, dlatego tygodniowe maksimum fali może być nieco "
    "niższe niż $\\gamma$."
)

st.subheader("Fale zimowe")
n_seasons, n_waves = gx.draws_summary(ex, 'winter')
vis_winter = sum(e['kind'] == 'winter' for e in visible)
first_season = f"{dates[0].year - 1}/{str(dates[0].year)[-2:]}"
last_year = dates[0].year + n_seasons - 1
st.markdown(
    "W każdym sezonie $j$ losujemy, czy jest fala – z prawdopodobieństwem $p_w$. Jeśli tak, startuje w tygodniu "
    "$t_0 = jP + u - t_1$, gdzie $u$ to tydzień roku ($u \\le 0$: grudzień poprzedniego roku), i dostaje "
    "własne $\\gamma$, $k$ i $\\theta$. Losowanie obejmuje też sezon sprzed początku szeregu (szereg może zacząć "
    "się w trakcie fali) i sezon po jego końcu. Fale sąsiednich sezonów mogą na siebie nachodzić – wtedy się "
    "sumują.\n\n"
    f"W tej trajektorii losowanie objęło {n_seasons} sezonów ({first_season} – {last_year - 1}/{str(last_year)[-2:]}). "
    f"Fala wypadła w {n_waves} z nich (oczekiwanie $p_w \\cdot {n_seasons}$ = "
    f"{num(e_par['p_winter_wave'] * n_seasons, '.1f')}), a w samym szeregu widać {vis_winter}."
)
st.markdown(md_table(
    ['Parametr', 'W kodzie', 'W scenariuszu'],
    [['$p_w$ – szansa fali w sezonie', '`p_winter_wave`', num(e_par['p_winter_wave'], '.2f')],
     ['$u$ – tydzień startu', '`wave_onset_week`', weeks_fmt(e_par['wave_onset_week'])],
     [r'$\gamma$ – wysokość w szczycie', '`min_gamma_wave`, `max_gamma_wave`',
      f"{pct(e_par['min_gamma_wave'], 0, sign=True)} … {pct(e_par['max_gamma_wave'], 0, sign=True)}"],
     ['$k$ – kształt', '`wave_k`', spec(e_par['wave_k'], lambda v: num(v, '.1f'))],
     [r'$\theta$ – skala czasu (tyg.)', '`wave_theta`', spec(e_par['wave_theta'], lambda v: num(v, '.1f'))]],
))

st.subheader("Skoki latem")
n_years, n_spikes = gx.draws_summary(ex, 'summer')
vis_summer = sum(e['kind'] == 'summer' for e in visible)
s_par = params['summer']
st.markdown(
    "W każdym roku z prawdopodobieństwem $p_s$ jest skok w tygodniu $\\mathrm{round}(jP + u - t_1)$ o wysokości "
    f"$\\gamma$. Z prawdopodobieństwem {num(s_par['p_second_week'], '.1f')} trwa też w następnym tygodniu, "
    "z wysokością $U(0{,}3;\\ 0{,}8)\\cdot\\gamma$ (stała w kodzie). To model fali upałów: krótko, ostro, latem.\n\n"
    f"W tej trajektorii skok wypadł w {n_spikes} z {n_years} losowań (oczekiwanie "
    f"{num(e_par['p_summer_spike'] * n_years, '.1f')}), w szeregu widać {vis_summer}."
)
st.markdown(md_table(
    ['Parametr', 'W kodzie', 'W scenariuszu'],
    [['$p_s$ – szansa skoku w roku', '`p_summer_spike`', num(e_par['p_summer_spike'], '.2f')],
     ['$u$ – tydzień skoku', '`spike_weeks`', weeks_fmt(e_par['spike_weeks'])],
     [r'$\gamma$ – wysokość', '`min_gamma_spike`, `max_gamma_spike`',
      f"{pct(e_par['min_gamma_spike'], 0, sign=True)} … {pct(e_par['max_gamma_spike'], 0, sign=True)}"],
     ['szansa 2. tygodnia', '`p_second_week`', num(s_par['p_second_week'], '.1f')]],
))

st.subheader("Pandemia")
pd_par = params['pandemic']
st.markdown(
    "Opcjonalna i najwyżej jedna na trajektorię. Pierwsza fala startuje jesienią (tydzień "
    f"$U({mnum(pd_par['onset_week'][0], '.0f')},\\ {mnum(pd_par['onset_week'][1], '.0f')})$) roku, który wypada w ułamku "
    f"$U({mnum(pd_par['start'][0], '.1f')};\\ {mnum(pd_par['start'][1], '.1f')})$ długości szeregu. Kolejne fale "
    f"startują co $U({mnum(pd_par['gap'][0], '.0f')},\\ {mnum(pd_par['gap'][1], '.0f')})$ tygodni. Fale są duże i długie: "
    f"$k \\sim U({mnum(pd_par['k'][0], '.0f')},\\ {mnum(pd_par['k'][1], '.0f')})$, "
    f"$\\theta \\sim U({mnum(pd_par['theta'][0], '.0f')},\\ {mnum(pd_par['theta'][1], '.0f')})$, więc szczyt wypada po "
    f"{num((pd_par['k'][0] - 1) * pd_par['theta'][0], '.0f')}–{num((pd_par['k'][1] - 1) * pd_par['theta'][1], '.0f')} "
    "tygodniach.\n\n"
    "Pandemia ma **własny generator liczb losowych**. Przy tym samym seedzie jej włączenie dodaje fale, ale "
    "nie zmienia bazy, fal zimowych, skoków ani szumu – sprawdzisz to przełącznikiem w panelu bocznym. "
    + ("W tej trajektorii pandemia jest wyłączona." if not pandemic else
       f"Liczba fal w tej trajektorii: {sum(e['kind'] == 'pandemic' for e in events)}.")
)
st.markdown(md_table(
    ['Parametr', 'W kodzie', 'W scenariuszu'],
    [['włączona', '`pandemic`', 'tak' if scenario.excess['pandemic'] else 'nie (można włączyć)'],
     ['liczba fal', '`pandemic_waves`', spec(e_par['pandemic_waves'], lambda v: num(v, '.0f'))],
     [r'$\gamma$ – wysokość fali', '`min_gamma_pandemic`, `max_gamma_pandemic`',
      f"{pct(e_par['min_gamma_pandemic'], 0, sign=True)} … {pct(e_par['max_gamma_pandemic'], 0, sign=True)}"]],
))

st.subheader("Zdarzenia w tej trajektorii")
if visible:
    table = pd.DataFrame([{
        'Składowa': KIND_LABELS[e['kind']],
        'Sezon / rok': e['label'],
        'Start': iso_week(date_at(dates, e['t0'])),
        'Szczyt': iso_week(date_at(dates, e['t_peak'])),
        'Wysokość γ': pct(e['gamma'], 1, sign=True),
        'k': '–' if e['kind'] == 'summer' else num(e['k'], '.2f'),
        'θ': '–' if e['kind'] == 'summer' else num(e['theta'], '.2f'),
        'Do szczytu (k−1)θ, tyg.': '–' if e['kind'] == 'summer' else num((e['k'] - 1) * e['theta'], '.1f'),
        'Tygodnie ≥ ½ γ': e['half_weeks'],
        '2. tydzień skoku': ('–' if e['kind'] != 'summer' else
                             'nie' if e['second_gamma'] is None else pct(e['second_gamma'], 1, sign=True)),
    } for e in visible])
    st.dataframe(table, hide_index=True, width='stretch', height=table_height(len(table), 640))
    hidden = len(events) - len(visible)
    events_err = gx.events_check(ex, events)
    st.caption(
        "Tydzień w formacie ISO (rok-Wtydzień) na umownej osi czasu. "
        + (f"Pominięto zdarzenia wylosowane w sezonach poza szeregiem, które nie dają w nim nadwyżki "
           f"(liczba: {hidden}). " if hidden else "")
        + ("Kontrola: krzywe zdarzeń z tabeli sumują się do składowych nadwyżki z generatora co do bitu."
           if events_err == 0 else f"Kontrola: maks. różnica sumy krzywych i składowych {num(events_err, '.1e')}.")
    )
else:
    no_excess_in_scenario = e_par['p_winter_wave'] == 0 and e_par['p_summer_spike'] == 0
    st.info("W tej trajektorii nie ma nadwyżki – "
            + ("scenariusz nie ma fal ani skoków" if no_excess_in_scenario
               else "nie wypadła żadna fala zimowa ani skok latem")
            + ", a pandemia jest wyłączona.")

if visible:
    if any(e['kind'] != 'summer' for e in visible):
        st.plotly_chart(gx.wave_shapes_figure(events, dark=dark), width='stretch')
        st.caption("Wylosowane fale wyrównane do startu $t_0$, z wartościami w tygodniach szeregu. Najedź na linię, "
                   "żeby zobaczyć sezon, $k$ i $\\theta$.")
    st.plotly_chart(gx.excess_relative_figure(ex, dark=dark), width='stretch')
    st.caption("Nadwyżka względna $r_t$ w całym szeregu – to losuje generator.")
    st.plotly_chart(gx.excess_absolute_figure(ex, dark=dark), width='stretch')
    st.caption("Ta sama nadwyżka w jednostkach współczynnika zgonów: $E_t = B_t r_t$ ułożone na linii bazowej. "
               "Fala o tej samej wysokości względnej daje więcej zgonów, gdy baza jest wyższa.")
#endregion

#region ===== 4. szum ======
st.header("4. Szum", anchor='szum')
sigma, phi = n_par['sigma'], n_par['phi']
eps = ex['eps']
st.latex(r"\varepsilon_t = \phi\,\varepsilon_{t-1} + \eta_t, \qquad \eta_t \sim N\big(0,\ \sigma^2(1-\phi^2)\big), "
         r"\qquad \varepsilon_0 \sim N(0,\ \sigma^2)")
st.markdown(
    "- Wariancja innowacji $\\sigma^2(1-\\phi^2)$ i start z $N(0, \\sigma^2)$ sprawiają, że szum jest stacjonarny od "
    "pierwszego tygodnia: $\\mathrm{Var}\\,\\varepsilon_t = \\sigma^2$ dla każdego $t$, a "
    "$\\mathrm{corr}(\\varepsilon_t, \\varepsilon_{t-h}) = \\phi^h$. Parametr $\\phi$ zmienia tylko „pamięć” "
    "szumu, a nie jego wielkość.\n"
    "- $\\sigma$ i $\\phi$ są w scenariuszach stałe, nie losowane. Dobrano je w kalibracji do odpornego "
    "odchylenia (MAD) i autokorelacji reszt w spokojnych tygodniach danych.\n"
    "- Szum mnoży całość, $y_t = (B_t + E_t)\\,e^{\\varepsilon_t}$, więc w jednostkach współczynnika jego "
    "odchylenie to ok. $\\sigma\\,(B_t + E_t)$ – większe zimą i w czasie fal.\n"
    f"- $e^{{\\varepsilon_t}}$ ma rozkład log-normalny. Mediana $y_t$ to $B_t + E_t$, a średnia jest wyższa o "
    f"$e^{{\\sigma^2/2}} - 1$, tutaj {pct(np.expm1(sigma ** 2 / 2), 3, sign=True)}."
)
st.markdown(md_table(
    ['Parametr', 'W kodzie', 'W scenariuszu', 'Zmierzone w tej trajektorii'],
    [[r'$\sigma$ – odchylenie', '`sigma`', num(sigma, '.3f'), f"{num(np.std(eps, ddof=1), '.4f')} (odchylenie standardowe)"],
     [r'$\phi$ – autokorelacja rzędu 1', '`phi`', num(phi, '.2f'), num(gx.acf(eps, 1)[0], '.3f')]],
))
col1, col2 = st.columns([3, 2])
with col1:
    st.plotly_chart(gx.noise_figure(ex, dark=dark), width='stretch')
    st.caption("Szum jako mnożnik: $y_t / (B_t + E_t) - 1 = e^{\\varepsilon_t} - 1$. Szare linie: $\\pm 2\\sigma$ "
               "– poza nimi leży ok. 5% tygodni.")
with col2:
    st.plotly_chart(gx.acf_figure(ex, dark=dark), width='stretch')
    st.caption("Autokorelacja szumu w tej trajektorii (słupki) i w modelu ($\\phi^h$). Różnice to losowość "
               f"skończonego szeregu ({n} tygodni).")
#endregion

#region ===== 5. złożenie ======
st.header("5. Złożenie: to widzi metoda", anchor='zlozenie')
noise_in_excess = (ex['b'] + ex['e']) * np.expm1(eps)   # y - B - E
st.latex(r"y_t = (B_t + E_t)\,e^{\varepsilon_t}")
st.markdown(
    "Metoda estymacji dostaje tylko $y_t$ (szara linia). Prawdziwe $B_t$ i $E_t$ służą do oceny: metryki "
    "linii bazowej porównują oszacowanie $\\hat B_t$ z $B_t$, a metryki nadwyżki – $y_t - \\hat B_t$ z $E_t$.\n\n"
    "Nawet idealna metoda ($\\hat B_t = B_t$) nie odtworzy nadwyżki dokładnie, bo "
    "$y_t - B_t = E_t + (B_t + E_t)(e^{\\varepsilon_t} - 1)$ – zawiera też szum. W tej trajektorii jego średnia "
    f"wartość bezwzględna to {num(np.mean(np.abs(noise_in_excess)), '.3g')}, czyli "
    f"{pct(np.mean(np.abs(noise_in_excess)) / np.mean(ex['b']), 1)} średniej bazy. Tego błędu żadna metoda nie usunie."
)
st.plotly_chart(gx.final_figure(ex, dark=dark), width='stretch')
st.caption("Czerwone pole: prawdziwa nadwyżka $E_t$ między $B_t$ a $B_t + E_t$.")
#endregion

#region ===== 6. porównanie z danymi ======
st.header("6. Porównanie z danymi", anchor='dane')
real = real_series(key)
st.markdown(
    "Generator ma przypominać dane **statystycznie**, a nie odtwarzać konkretne lata. Fale wypadają w innych "
    "sezonach niż w rzeczywistości, a pandemia w innym roku. Kalibracja polegała na tym, że te same cechy liczymy "
    "dla danych i dla wielu trajektorii **tą samą procedurą** – baza z pipeline'u OLS | MRS, reszty "
    "$r_t = y_t / \\hat B_t - 1$ – i dobieramy parametry tak, żeby dane mieściły się w typowym zakresie "
    "generatora. Szczegóły: `notes/generator_kalibracja.md`."
)
st.plotly_chart(gx.data_comparison_figure(real, ex, scenario.label.split(' – ', 1)[-1], dark=dark), width='stretch')
with st.spinner(f"Liczę cechy {N_SIM_FEATURES} trajektorii scenariusza…"):
    sim = generator_features(key, pandemic)
data_f = series_features(real.to_numpy(), real.index, exclude_years=() if pandemic else PANDEMIC_YEARS)
traj_f = series_features(ex['y'], dates)
rows = []
for name, label in FEATURE_LABELS.items():
    p10, p90 = sim[name].quantile(0.1), sim[name].quantile(0.9)
    inside = ('–' if not np.isfinite(data_f[name]) or not np.isfinite(p10)
              else 'tak' if p10 <= data_f[name] <= p90 else 'nie')
    rows.append({'Cecha': label, 'Dane STMF': feature(name, data_f[name]), 'Ta trajektoria': feature(name, traj_f[name]),
                 'Generator: mediana': feature(name, sim[name].median()),
                 'Generator: p10–p90': f"{feature(name, p10)} … {feature(name, p90)}",
                 'Dane w p10–p90': inside})
st.dataframe(pd.DataFrame(rows), hide_index=True, width='stretch', height=table_height(len(rows)))
st.caption(
    f"Generator: {N_SIM_FEATURES} trajektorii scenariusza{pandemic_note} (seed 42, niezależnie od panelu bocznego). "
    "Epizod nadwyżki to odcinek tygodni z $r_t > 1{,}5\\sigma$, w którym choć raz $r_t > 3\\sigma$. "
    + ("Pandemia wyłączona, więc epizody w danych liczone bez lat 2020–2022. " if not pandemic else
       "Z pandemią epizody w danych liczone na całym szeregu. ")
    + "„nie” przy tych samych zaokrąglonych liczbach oznacza wartość tuż za granicą przedziału. "
    + "Zmiana trendu to stosunek średniej oszacowanej bazy w ostatnim i pierwszym pełnym roku, dlatego nie równa "
    "się $\\Delta$ z kroku 1 (zmianie między skrajnymi tygodniami prawdziwego trendu)."
)
#endregion

#region ===== 7. ograniczenia ======
st.header("7. Czego model nie ma", anchor='ograniczenia')
st.markdown(
    "- **Jeden szczyt na sezon.** Prawdziwy sezon grypy ma czasem dwa szczyty (grypa A, potem B), a model ma jedną "
    "falę. Epizody w grupach 65+ są przez to o ok. tydzień krótsze niż w danych.\n"
    "- **Ta sama sezonowość co roku** – bez zmian amplitudy i fazy między latami.\n"
    "- **Brak ujemnej nadwyżki**, np. niedoboru zgonów po fali (efekt żniw).\n"
    "- **Szum log-normalny zamiast Poissona.** Przy małej liczbie zgonów (0–14 lat, ok. 50 tygodniowo) to "
    "przybliżenie.\n"
    "- **Trend deterministyczny** – gładka krzywa bez losowych zmian kierunku. W modelu Lee-Cartera trend jest "
    "błądzeniem losowym.\n"
    "- **Najwyżej jedna pandemia** na trajektorię, zawsze z 2–3 falami.\n"
    "- **Grupy wiekowe niezależne.** Każda grupa ma osobny scenariusz, a trajektorie różnych grup nie mają nic "
    "wspólnego – ani wspólnych sezonów grypy, ani wspólnej pandemii.\n"
    "- **Tylko obie płcie łącznie.** Nie ma osobnych scenariuszy dla kobiet i mężczyzn."
)
#endregion

#region ===== 8. kod ======
st.header("8. Gdzie to jest w kodzie", anchor='kod')
st.markdown(md_table(
    ['Co', 'Gdzie'],
    [['trend i sezonowość', '`BaselineGenerator.create_seasonal_baseline` – `scr/automated_analysis/baseline_gen.py`'],
     ['fale, skoki, pandemia', '`ExcessGenerator.get_seasonal_excess` (`create_winter_waves`, `create_summer_spikes`, '
      '`create_pandemic_waves`, kształt `_pulse`) – `scr/automated_analysis/excess_gen.py`'],
     ['szum', '`ExcessGenerator.generate_epsilon` – `scr/automated_analysis/excess_gen.py`'],
     ['presety grup wiekowych', '`SCENARIOS`, `Scenario.generate` – `scr/automated_analysis/scenarios.py`'],
     ['sprawdzenie na danych', '`python -m scr.automated_analysis.calibration` – `scr/automated_analysis/calibration.py`'],
     ['opis modelu i kalibracji', '`notes/generator_model.md`, `notes/generator_kalibracja.md`'],
     ['ta zakładka', '`scr/app/views/generator.py`, `scr/app/generator_explainer.py`']],
))
#endregion
