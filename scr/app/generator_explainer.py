"""Zakładka „Generator trajektorii” - dane i wykresy (układ strony i tekst: views/generator.py).

Wszystko, co pokazuje zakładka, pochodzi z jednego wywołania Scenario.generate(..., parts=...),
czyli z tego samego kodu, którego używa porównywarka. Składowe na wykresach są dokładnie
tymi, z których powstała trajektoria - reconstruction_error() sprawdza to co do bitu.
"""
import inspect

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from scr.automated_analysis.baseline_gen import BaselineGenerator
from scr.automated_analysis.calibration import synthetic_dates
from scr.automated_analysis.excess_gen import ExcessGenerator
from scr.automated_analysis.monte_carlo_tester import MonteCarloTester
from scr.automated_analysis.scenarios import SCENARIOS

#region ===== kolory i formatowanie ======
# Każda składowa ma jeden kolor na wszystkich wykresach zakładki, osobno dobrany do jasnego
# i ciemnego motywu (tło wykresów ustawia motyw Streamlita). Barwy z palety referencyjnej skilla
# dataviz; sprawdzone na daltonizm na obu tłach: stos nadwyżki (zima/lato/pandemia) oraz trio
# trend/sezonowość/szum - każda para ΔE >= 12 w symulacji protanopii i deuteranopii.
PALETTES = {
    'light': {
        'observed': '#9c9c9c',    # y_t - to, co widzi metoda
        'baseline': '#191919',    # B_t
        'trend': '#257de0',
        'season': '#f47230',
        'winter': '#6a4ce2',
        'summer': '#f2a600',
        'pandemic': '#e24d8b',
        'noise': '#00b894',
        'excess_fill': 'rgba(236,70,71,0.35)',   # nadwyżka razem - czerwień jak w „Automatycznej analizie”
        'reference': '#a0a0a0',
        'grid': '#e7e7e7',
        'text': '#191919',
        'text2': '#666666',
    },
    'dark': {
        'observed': '#7c7c7c',
        'baseline': '#efefef',
        'trend': '#338ced',
        'season': '#e76624',
        'winter': '#9887ef',
        'summer': '#d28e05',
        'pandemic': '#e24d8b',
        'noise': '#00a888',
        'excess_fill': 'rgba(235,98,99,0.40)',
        'reference': '#6b6b6b',
        'grid': '#303030',
        'text': '#efefef',
        'text2': '#9c9c9c',
    },
}


def palette(dark=False):
    return PALETTES['dark' if dark else 'light']


KIND_LABELS = {'winter': 'fale zimowe', 'summer': 'skoki latem', 'pandemic': 'pandemia'}


def num(x, fmt='.3g'):
    """Liczba z przecinkiem dziesiętnym i znakiem minus (−) zamiast dywizu."""
    return format(x, fmt).replace('.', ',').replace('-', '−')


def pct(x, digits=1, sign=False):
    """Ułamek jako procent z przecinkiem: 0.123 -> '12,3%'."""
    return num(x, f"{'+' if sign else ''}.{digits}%")


def spec(value, fmt=num):
    """Parametr scenariusza: stała albo przedział (lo, hi) - losowanie z U(lo, hi)."""
    if np.ndim(value) == 0:
        return fmt(value)
    lo, hi = value
    return f"{fmt(lo)} … {fmt(hi)}"


def iso_week(date):
    iso = date.isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def date_at(dates, t):
    """Data dla (ułamkowego) tygodnia t na umownej osi czasu (t = 0 -> dates[0])."""
    return dates[0] + pd.Timedelta(days=7 * float(t))
#endregion


#region ===== trajektoria i parametry ======
def example_trajectory(scenario_key, seed, index=0, excess=None):
    """Trajektoria nr `index` z porównywarki: MonteCarloTester z tym seedem i scenariuszem
    (domyślne n), kolejne wywołania Scenario.generate - jak w perform_test. excess - nadpisania
    parametrów jak w porównywarce (tu: pandemia)."""
    scenario = SCENARIOS[scenario_key]
    tester = MonteCarloTester(seed=seed, scenario=scenario)
    for _ in range(index + 1):
        parts = {}
        b, e, eps = scenario.generate(tester.bgen, tester.rng, excess=excess, parts=parts)
    return {
        'scenario': scenario_key, 'seed': seed, 'index': index,
        'b': b, 'e': e, 'eps': eps, 'y': (b + e) * np.exp(eps),   # y jak w MonteCarloTester
        'parts': parts, 'dates': synthetic_dates(len(b)),
    }


def _defaults(func):
    return {name: p.default for name, p in inspect.signature(func).parameters.items()
            if p.default is not inspect.Parameter.empty}


def effective_params(ex):
    """Wszystkie parametry, z którymi faktycznie działał generator (scenariusz kalibrowany): wartości
    scenariusza uzupełnione domyślnymi z sygnatur funkcji (np. krzywizna trendu, kształt fal)."""
    kw = ex['parts']['kwargs']
    return {
        'baseline': {**_defaults(BaselineGenerator.create_seasonal_baseline), **kw['baseline']},
        'excess': {**_defaults(ExcessGenerator.get_seasonal_excess), **kw['excess']},
        'summer': _defaults(ExcessGenerator.create_summer_spikes),
        'pandemic': _defaults(ExcessGenerator.create_pandemic_waves),
        'noise': {**_defaults(ExcessGenerator.generate_epsilon), **kw['noise']},
    }


def reconstruction_error(ex):
    """Maks. |składowe złożone ponownie - wynik generatora| dla B_t i E_t (0 = co do bitu)."""
    bp, ep, b = ex['parts']['baseline'], ex['parts']['excess'], ex['b']
    b_rec = bp['level'] * np.exp(bp['log_trend'] + bp['log_season'])
    e_rec = b * (ep['winter'] + ep['summer'] + ep['pandemic']) * ep['scale']
    return float(np.max(np.abs(b_rec - b))), float(np.max(np.abs(e_rec - ex['e'])))


def excess_events(ex):
    """Wylosowane zdarzenia nadwyżki (scenariusze kalibrowane), każde z własną krzywą r_t.

    Krzywą fali liczy ExcessGenerator._pulse - ta sama funkcja co w generatorze (nic nie losuje).
    visible - czy zdarzenie choć w jednym tygodniu szeregu daje ponad 0,1% nadwyżki.
    """
    b, dates = ex['b'], ex['dates']
    n = len(b)
    shape = ExcessGenerator(b)
    base_year = dates[0].year
    rows = []
    for ev in ex['parts']['excess']['events']:
        if not ev['drawn']:
            continue
        kind = ev['kind']
        if kind == 'summer':
            t = int(ev['t0'])
            curve = np.zeros(n)
            if 0 <= t < n:
                curve[t] = ev['gamma']
                if ev['second_gamma'] is not None:
                    curve[t + 1] = ev['second_gamma']
            k = theta = np.nan
            t_peak = float(t)
        else:
            k, theta = ev['k'], ev['theta']
            curve = ev['gamma'] * shape._pulse(ev['t0'], k, theta)
            t_peak = ev['t0'] + (k - 1) * theta
        year = base_year + ev['year']
        label = {'winter': f"{year - 1}/{str(year)[-2:]}", 'summer': str(year),
                 'pandemic': f"fala {ev.get('wave', 0) + 1}"}[kind]
        rows.append({
            'kind': kind, 'label': label, 'year_index': ev['year'], 't0': ev['t0'], 't_peak': t_peak,
            'gamma': ev['gamma'], 'k': k, 'theta': theta, 'second_gamma': ev.get('second_gamma'),
            'curve': curve, 'visible': bool(curve.max() > 1e-3),
            'half_weeks': int((curve >= 0.5 * ev['gamma']).sum()),
        })
    return rows


def events_check(ex, events):
    """Maks. |suma krzywych zdarzeń - składowa z generatora| (0 = tabela zdarzeń jest kompletna)."""
    ep = ex['parts']['excess']
    worst = 0.0
    for kind in KIND_LABELS:
        total = np.zeros(len(ex['b']))
        for ev in events:
            if ev['kind'] == kind:
                total = total + ev['curve']
        worst = max(worst, float(np.max(np.abs(total - ep[kind]))))
    return worst


def draws_summary(ex, kind):
    """(liczba losowań, liczba trafień) dla fal zimowych / skoków latem."""
    evs = [e for e in ex['parts']['excess']['events'] if e['kind'] == kind]
    return len(evs), sum(e['drawn'] for e in evs)


def acf(x, lags):
    x = np.asarray(x) - np.mean(x)
    denom = np.sum(x * x)
    return np.array([np.sum(x[h:] * x[:-h]) / denom for h in range(1, lags + 1)])
#endregion


#region ===== wygląd wykresów ======
def _style(fig, height, c, legend=True):
    """Wspólny wygląd. Tło, czcionkę i osie bierze motyw Streamlita (jasny lub ciemny)."""
    fig.update_layout(
        height=height, separators=', ', hovermode='x unified', showlegend=legend,
        margin=dict(t=60, b=40, l=70, r=20),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='left', x=0),
        hoverlabel=dict(namelength=-1),
    )
    fig.update_xaxes(showgrid=False, ticks='outside')
    fig.update_yaxes(showgrid=True, gridcolor=c['grid'], zeroline=False, ticks='outside')
    for ann in fig.layout.annotations:   # tytuły paneli: do lewej, tekstem drugorzędnym
        if ann.xref == 'paper' and ann.yref == 'paper':   # tylko tytuły paneli (make_subplots)
            ann.update(x=0, xanchor='left', font=dict(size=12, color=c['text2']))
    return fig


def _date_axis(fig):
    fig.update_xaxes(hoverformat='%d.%m.%Y (tydz. %V)')


def _line(x, y, name, color, width=1.5, **kw):
    return go.Scatter(x=x, y=y, name=name, mode='lines', line=dict(color=color, width=width), **kw)


def _ratio_axis(fig, row=None, col=None, sign=True):
    """Oś w procentach poziomu (wartości to ułamki)."""
    fig.update_yaxes(tickformat='+.0%' if sign else '.0%', hoverformat='+.1%' if sign else '.1%',
                     row=row, col=col)
#endregion


#region ===== scenariusze kalibrowane - wykresy ======
def trajectory_figure(ex, dark=False):
    """Sama syntetyczna trajektoria y_t - to, co dostaje metoda estymacji."""
    c = palette(dark)
    fig = go.Figure(_line(ex['dates'], ex['y'], 'trajektoria y', c['observed'], 1.2))
    _style(fig, 360, c, legend=False)
    fig.update_layout(margin=dict(t=20))
    _date_axis(fig)
    fig.update_yaxes(title_text='współczynnik zgonów', hoverformat='.4~g')
    return fig


def decomposition_figure(ex, dark=False):
    """Rozkład trajektorii: y i B, trend, sezonowość, nadwyżka (stos), szum - wspólna oś czasu."""
    c = palette(dark)
    bp, ep = ex['parts']['baseline'], ex['parts']['excess']
    x = ex['dates']
    fig = make_subplots(
        rows=5, cols=1, shared_xaxes=True, vertical_spacing=0.045, row_heights=[0.32, 0.17, 0.17, 0.17, 0.17],
        subplot_titles=('Obserwacja y<sub>t</sub> i linia bazowa B<sub>t</sub> (współczynnik zgonów)',
                        'Trend L·e<sup>T</sup> (współczynnik zgonów)',
                        'Sezonowość e<sup>S</sup> − 1 (względem trendu)',
                        'Nadwyżka r<sub>t</sub> (względem bazy)',
                        'Szum e<sup>ε</sup> − 1 (względem B + E)'),
    )
    fig.add_trace(_line(x, ex['y'], 'obserwacja y', c['observed'], 1), row=1, col=1)
    fig.add_trace(_line(x, ex['b'], 'linia bazowa B', c['baseline']), row=1, col=1)
    fig.add_trace(_line(x, bp['level'] * np.exp(bp['log_trend']), 'trend', c['trend'], 2), row=2, col=1)
    fig.add_trace(_line(x, np.expm1(bp['log_season']), 'sezonowość', c['season']), row=3, col=1)
    for kind in KIND_LABELS:
        if ep[kind].any():
            fig.add_trace(go.Scatter(x=x, y=ep[kind] * ep['scale'], name=KIND_LABELS[kind], mode='lines',
                                     stackgroup='r', line=dict(width=0.8, color=c[kind]), fillcolor=c[kind]),
                          row=4, col=1)
    fig.add_trace(_line(x, np.expm1(ex['eps']), 'szum', c['noise'], 0.8), row=5, col=1)
    _style(fig, 980, c)
    _date_axis(fig)
    fig.update_yaxes(hoverformat='.4~g', row=1, col=1)
    fig.update_yaxes(hoverformat='.4~g', row=2, col=1)
    for row in (3, 4, 5):
        _ratio_axis(fig, row=row, col=1)
    fig.update_yaxes(rangemode='tozero', row=4, col=1)
    return fig


def trend_figure(ex, dark=False):
    """Trend L·e^T, prosta (na skali log) przez jego końce i poziom L."""
    c = palette(dark)
    bp = ex['parts']['baseline']
    x = ex['dates']
    xs = np.linspace(0, 1, len(ex['b']))   # jak BaselineGenerator.x
    trend = bp['level'] * np.exp(bp['log_trend'])
    chord = bp['level'] * np.exp(bp['log_trend'] - bp['curvature'] * xs * (xs - 1))
    fig = go.Figure()
    fig.add_trace(_line(x, chord, 'bez krzywizny (κ = 0): prosta na skali log przez końce trendu',
                        c['reference'], 1))
    fig.add_trace(_line(x, trend, 'trend L·e<sup>T</sup>', c['trend'], 2.5))
    fig.add_hline(y=bp['level'], line_width=1, line_color=c['reference'],
                  annotation_text=f"L = {num(bp['level'], '.4g')}", annotation_position='top left',
                  annotation_font_color=c['text2'])
    for i, pos in ((0, 'right'), (-1, 'left')):
        fig.add_annotation(x=x[i], y=trend[i], text=num(trend[i], '.4g'), showarrow=False,
                           xanchor=pos, xshift=-6 if pos == 'right' else 6, font=dict(color=c['text']))
    _style(fig, 380, c)
    _date_axis(fig)
    fig.update_yaxes(title_text='współczynnik zgonów', hoverformat='.4~g')
    fig.update_xaxes(range=[x[0] - pd.Timedelta(days=500), x[-1] + pd.Timedelta(days=500)])
    return fig


def season_profile(ex):
    """Profil sezonowości w pierwszym roku szeregu (tygodnie 1-52) i wersja bez 2. harmonicznej."""
    bp = ex['parts']['baseline']
    t = np.arange(52)
    weeks = t + bp['start_week']
    season = bp['log_season'][:52]
    # sama 1. harmoniczna (w = 0): wtedy s̃ = cos φ dokładnie, bo normalizacja nic nie zmienia
    first = bp['seasonality_amp'] * np.cos(2 * np.pi * (t + bp['start_week'] - bp['peak_week']) / bp['period'])
    return weeks, season, first


def season_profile_figure(ex, dark=False):
    c = palette(dark)
    weeks, season, first = season_profile(ex)
    peak, trough = int(np.argmax(season)), int(np.argmin(season))
    fig = go.Figure()
    fig.add_trace(_line(weeks, np.expm1(first), 'sama 1. harmoniczna (w = 0)', c['reference'], 1))
    fig.add_trace(go.Scatter(x=weeks, y=np.expm1(season), name='sezonowość e<sup>S</sup> − 1', mode='lines+markers',
                             line=dict(color=c['season'], width=2), marker=dict(size=5)))
    for i, text in ((peak, 'szczyt'), (trough, 'dołek')):
        fig.add_annotation(x=weeks[i], y=np.expm1(season[i]), text=f"{text}: tydz. {weeks[i]}",
                           showarrow=True, arrowhead=0, ax=0, ay=-28 if text == 'szczyt' else 28,
                           font=dict(color=c['text']))
    fig.add_hline(y=0, line_width=1, line_color=c['reference'])
    _style(fig, 360, c)
    _ratio_axis(fig)
    fig.update_xaxes(title_text='tydzień roku', dtick=4, tick0=1, range=[0.5, 52.5])
    fig.update_yaxes(title_text='względem trendu')
    return fig


def baseline_figure(ex, dark=False):
    c = palette(dark)
    bp = ex['parts']['baseline']
    x = ex['dates']
    fig = go.Figure()
    fig.add_trace(_line(x, ex['b'], 'linia bazowa B = L·e<sup>T + S</sup>', c['baseline'], 1.2))
    fig.add_trace(_line(x, bp['level'] * np.exp(bp['log_trend']), 'trend L·e<sup>T</sup>', c['trend'], 2))
    _style(fig, 360, c)
    _date_axis(fig)
    fig.update_yaxes(title_text='współczynnik zgonów', hoverformat='.4~g')
    return fig


def wave_shapes_figure(events, dark=False):
    """Wylosowane fale (zimowe i pandemii) wyrównane do startu: γ·g(t - t0) w tygodniach szeregu."""
    c = palette(dark)
    fig = go.Figure()
    shown = set()
    for ev in events:
        if ev['kind'] == 'summer' or not ev['visible']:
            continue
        idx = np.flatnonzero(ev['curve'] > 0)
        fig.add_trace(go.Scatter(
            x=idx - ev['t0'], y=ev['curve'][idx], mode='lines', name=KIND_LABELS[ev['kind']],
            legendgroup=ev['kind'], showlegend=ev['kind'] not in shown,
            line=dict(color=c[ev['kind']], width=1.5),
            hovertemplate=(f"{ev['label']}<br>%{{x:.1f}} tyg. od startu: %{{y:+.1%}}"
                           f"<br>k = {num(ev['k'], '.2f')}, θ = {num(ev['theta'], '.2f')}<extra></extra>"),
        ))
        shown.add(ev['kind'])
    _style(fig, 340, c)
    fig.update_layout(hovermode='closest')
    _ratio_axis(fig)
    fig.update_xaxes(title_text='tygodnie od startu fali t₀', range=[0, 40])
    fig.update_yaxes(title_text='nadwyżka r (względem bazy)', rangemode='tozero')
    return fig


def excess_relative_figure(ex, dark=False):
    c = palette(dark)
    ep = ex['parts']['excess']
    x = ex['dates']
    fig = go.Figure()
    for kind in KIND_LABELS:
        if ep[kind].any():
            fig.add_trace(go.Scatter(x=x, y=ep[kind] * ep['scale'], name=KIND_LABELS[kind], mode='lines',
                                     stackgroup='r', line=dict(width=0.8, color=c[kind]), fillcolor=c[kind]))
    _style(fig, 340, c)
    _date_axis(fig)
    _ratio_axis(fig)
    fig.update_yaxes(title_text='r (względem bazy)', rangemode='tozero')
    return fig


def excess_absolute_figure(ex, dark=False):
    """B_t i nadwyżka w jednostkach współczynnika: kolejne składniki B·r ułożone na bazie."""
    c = palette(dark)
    ep = ex['parts']['excess']
    x = ex['dates']
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=ex['b'], name='linia bazowa B', mode='lines', stackgroup='abs',
                             line=dict(color=c['baseline'], width=1.2), fillcolor='rgba(0,0,0,0)'))
    for kind in KIND_LABELS:
        if ep[kind].any():
            fig.add_trace(go.Scatter(x=x, y=ex['b'] * ep[kind] * ep['scale'], name=f"B·r: {KIND_LABELS[kind]}",
                                     mode='lines', stackgroup='abs', line=dict(width=0.5, color=c[kind]),
                                     fillcolor=c[kind]))
    _style(fig, 380, c)
    _date_axis(fig)
    fig.update_yaxes(title_text='współczynnik zgonów', hoverformat='.4~g', rangemode='tozero')
    return fig


def noise_figure(ex, dark=False):
    c = palette(dark)
    sigma = effective_params(ex)['noise']['sigma']
    x = ex['dates']
    fig = go.Figure()
    fig.add_trace(_line(x, np.expm1(ex['eps']), 'szum e<sup>ε</sup> − 1', c['noise'], 0.9))
    for sgn in (1, -1):
        fig.add_hline(y=np.expm1(sgn * 2 * sigma), line_width=1, line_color=c['reference'],
                      annotation_text=f"e<sup>{'+' if sgn > 0 else '−'}2σ</sup> − 1", annotation_position='right',
                      annotation_font_color=c['text2'])
    _style(fig, 320, c, legend=False)
    _date_axis(fig)
    _ratio_axis(fig)
    fig.update_yaxes(title_text='mnożnik y względem B + E')
    return fig


def acf_figure(ex, lags=12, dark=False):
    c = palette(dark)
    phi = effective_params(ex)['noise']['phi']
    h = np.arange(1, lags + 1)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=h, y=acf(ex['eps'], lags), name='w tej trajektorii', marker_color=c['noise'],
                         hovertemplate='opóźnienie %{x}: %{y:.3f}<extra>w tej trajektorii</extra>'))
    fig.add_trace(go.Scatter(x=h, y=phi ** h, name='teoretycznie φ<sup>h</sup>', mode='lines+markers',
                             line=dict(color=c['baseline'], width=1.5), marker=dict(size=8),
                             hovertemplate='opóźnienie %{x}: %{y:.3f}<extra>φ^h</extra>'))
    _style(fig, 320, c)
    fig.update_layout(hovermode='closest', bargap=0.35)
    fig.update_xaxes(title_text='opóźnienie h (tygodnie)', dtick=1)
    fig.update_yaxes(title_text='autokorelacja', hoverformat='.3f')
    return fig


def final_figure(ex, dark=False):
    c = palette(dark)
    x = ex['dates']
    fig = go.Figure()
    fig.add_trace(_line(x, ex['b'], 'linia bazowa B', c['baseline'], 1.2))
    fig.add_trace(go.Scatter(x=x, y=ex['b'] + ex['e'], name='nadwyżka E (pole nad B)', mode='lines',
                             line=dict(width=0, color=c['excess_fill']), fill='tonexty',
                             fillcolor=c['excess_fill'], hovertemplate='B + E: %{y:.4~g}<extra></extra>'))
    fig.add_trace(_line(x, ex['y'], 'obserwacja y = (B + E)·e<sup>ε</sup>', c['observed'], 1))
    _style(fig, 420, c)
    _date_axis(fig)
    fig.update_yaxes(title_text='współczynnik zgonów', hoverformat='.4~g')
    return fig


def data_comparison_figure(real, ex, label, dark=False):
    """Dane STMF i trajektoria jedna pod drugą, na wspólnej osi czasu i wspólnej skali Y."""
    c = palette(dark)
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
                        subplot_titles=(f'Dane STMF: Polska, obie płcie, {label}', 'Ta trajektoria (generator)'))
    fig.add_trace(_line(real.index, real.to_numpy(), 'dane STMF', c['observed'], 1), row=1, col=1)
    fig.add_trace(_line(ex['dates'], ex['y'], 'trajektoria y', c['observed'], 1), row=2, col=1)
    fig.add_trace(_line(ex['dates'], ex['b'], 'prawdziwa baza B (tylko w trajektorii)', c['baseline'], 1.2),
                  row=2, col=1)
    lo = min(real.min(), ex['y'].min())
    hi = max(real.max(), ex['y'].max())
    pad = 0.04 * (hi - lo)
    _style(fig, 560, c)
    _date_axis(fig)
    fig.update_yaxes(range=[lo - pad, hi + pad], hoverformat='.4~g', title_text='współczynnik zgonów')
    return fig
#endregion
