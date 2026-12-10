import pandas as pd
import numpy as np
from dataclasses import dataclass, field
import plotly.graph_objects as go
from plotly.colors import qualitative
from plotly.subplots import make_subplots
from scr.preprocessing.unify_timeaxis import include_weeks_in_years

SEX_LABELS = {'b': 'obie płcie', 'm': 'mężczyźni', 'f': 'kobiety'}

# (linia, wypełnienie) - matplotlibowe tab:red / tab:blue z alpha=0.6, jak w notebooku
EXCESS_POS_COLORS = ('rgb(214,39,40)', 'rgba(214,39,40,0.6)')
EXCESS_NEG_COLORS = ('rgb(31,119,180)', 'rgba(31,119,180,0.6)')

# Znaczniki outlierów nad słupkami: kolejne metody w kolejnych "wierszach" nad słupkiem
# (odstęp jako ułamek zakresu danych), żeby kropki kilku metod się nie zasłaniały
OUTLIER_ROW_GAP = 0.03

# Nadwyżka na wykresie w przeliczeniu na 100 tys. osób (jak metryki w porównywarce)
PER_100K = 1e5


@dataclass
class Analyzer:
    df:pd.DataFrame
    timecol:str = "Year/Week"
    sexcol:str = "Sex"
    # Wyniki metod (LTSC i maska outlierów) - każda metoda liczy się raz na (płeć, grupa),
    # a nie osobno dla każdego wykresu i tabeli. Klucz zawiera obiekt funkcji, więc po
    # przeładowaniu zmienionego modułu z metodami wynik liczy się od nowa.
    _cache:dict = field(default_factory=dict, init=False, repr=False, compare=False)

    #region ======== metody ========
    def _fetch_methods(self):
        from scr.estim_methods.baselines import BASELINE_ESTIMATION_METHODS
        from scr.estim_methods.custom import CUSTOM_ESTIMATION_METHODS
        self.baseline_methods = BASELINE_ESTIMATION_METHODS
        self.custom_methods = CUSTOM_ESTIMATION_METHODS

    @staticmethod
    def excess_methods(all_methods):
        """Metody, dla których rysujemy Excess - bez ORG (P - P = 0 zawsze)."""
        from scr.estim_methods.baselines import ORG_METHOD_NAME
        return [m for m in all_methods if m != ORG_METHOD_NAME]

    def _get_method(self, method):
        """method to nazwa z rejestru albo sam obiekt metody (np. IterativePipeline z aplikacji)."""
        if callable(method):
            return method
        self._fetch_methods()
        if method in self.baseline_methods:
            return self.baseline_methods[method]
        return self.custom_methods[method]

    def short_name(self, method):
        func = self._get_method(method)
        return getattr(func, 'short_name', None) or getattr(func, 'name', None) or str(method)

    def get_tags(self, method):
        return getattr(self._get_method(method), 'tags', method)

    def method_label(self, method):
        """Krótka nazwa z oznaczeniem odporności, np. 'sin-EWMA [nieodporna]'."""
        return f"{self.short_name(method)} [{'odporna' if ('robust' in self.get_tags(method)) else 'nieodporna'}]"


    
    #endregion

    #region ======== dane i obliczenia ========
    @staticmethod
    def age_label(col):
        """Nazwa grupy do wyświetlenia - bez '.1', które pandas dokleja kolumnom współczynników."""
        return col.removesuffix('.1')

    @staticmethod
    def effective_age_groups(age_groups):
        """Grupy faktycznie rysowane - Total.1 pomijamy, gdy wybrano też inne grupy."""
        groups = list(age_groups)
        if "Total.1" in groups and len(groups) != 1:
            groups.remove("Total.1")
        return groups

    def _prepare(self, sex):
        """Dane jednej płci, posortowane po czasie, z dodaną kolumną czasu."""
        if sex not in SEX_LABELS:
            raise ValueError(f'sex musi być jednym z {list(SEX_LABELS)}')

        # W pliku STMF każdy tydzień występuje 3 razy (m, f, b) - bez filtra
        # metody dostawałyby przemieszane szeregi różnych płci
        df_filtered = self.df[self.df[self.sexcol] == sex].copy()

        df_filtered = include_weeks_in_years(df=df_filtered)

        return df_filtered.sort_values(self.timecol).reset_index(drop=True)

    def _result(self, method, col, sex):
        """(LTSC_t, maska outlierów albo None) - z pamięci, jeśli już liczone.

        Metody z run() (IterativePipeline) zwracają też maskę tygodni uznanych przez
        filtr za outliery - liczone jednym wywołaniem, bez drugiego przebiegu pętli.
        Pozostałe metody dają tylko LTSC (maska None).
        """
        func = self._get_method(method)
        key = (sex, col, method, func)
        if key not in self._cache:
            P = self._prepare(sex)[col].to_numpy(dtype=float, copy=True)
            if hasattr(func, 'run'):
                B, mask = func.run(P)
                self._cache[key] = (np.asarray(B, dtype=float), np.asarray(mask, dtype=bool))
            else:
                self._cache[key] = (np.asarray(func(P), dtype=float), None)
        return self._cache[key]

    def estimate(self, method, col, sex):
        """LTSC_t metody dla jednej grupy i płci."""
        return self._result(method, col, sex)[0]

    def outliers(self, method, col, sex):
        """Maska tygodni uznanych za outliery (None - metoda bez filtra outlierów)."""
        return self._result(method, col, sex)[1]

    def excess(self, method, col, sex):
        """Excess_t = P_t - LTSC_t (nadwyżka bezwzględna, w jednostkach szeregu)."""
        P = self._prepare(sex)[col].to_numpy(dtype=float)
        return P - self.estimate(method, col, sex)
    #endregion

    #region ======== wygląd ========
    @staticmethod
    def _legend_layout(title_text):
        #vibecoded legend
        return dict(
            # 1. Wymuszenie dodatkowego miejsca na dole płótna (b = bottom margin)
            margin=dict(b=120),

            # 2. Wypchnięcie legendy poza obszar wykresu
            legend=dict(
                orientation="h",
                yanchor="top",     # Zaczepiamy za GÓRNĄ krawędź legendy...
                y=-0.25,           # ...i spychamy ją poniżej osi X
                xanchor="center",
                x=0.5,
                title_text=title_text,
                font=dict(size=10)
            )
        )

    @staticmethod
    def _notebook_axes(fig, x):
        """Biały wykres z ramką, bez siatki - jak matplotlib w notebookach."""
        fig.update_xaxes(showline=True, mirror=True, linecolor='black', ticks='outside',
                         tickformat='d', tick0=2000, showgrid=False, zeroline=False,
                         range=[x.min() - 1, x.max() + 1],
                         hoverformat='.2f')  # bez tego etykieta na osi zaokrągla tydzień do pełnego roku
        fig.update_yaxes(showline=True, mirror=True, linecolor='black', ticks='outside',
                         showgrid=False, zeroline=False)
    #endregion

    #region ======== wykresy ========
    def generate_plot(self, age_groups, all_methods, sex='b'):
        df_filtered = self._prepare(sex)
        x = df_filtered[self.timecol]
        weeks = df_filtered[['Year', 'Week']].to_numpy()
        # Podpowiedź: rok i tydzień zamiast ułamkowego roku ('2,022.731')
        hovertemplate = '%{customdata[0]}, tydz. %{customdata[1]}: %{y:.5f}<extra>%{fullData.name}</extra>'

        fig = go.Figure()
        # Kolory jak przy automatycznym przydziale Plotly (kolejne ślady), ale nadane
        # jawnie - znaczniki outlierów dostają kolor swojej metody
        colors = iter(qualitative.Plotly * (1 + len(all_methods)))

        for col in self.effective_age_groups(age_groups):
            P = df_filtered[col].to_numpy(dtype=float)
            fig.add_trace(go.Bar(
                x=x,
                y=P,
                name=self.age_label(col),
                marker_color=next(colors),
                marker_line_width=0,
                customdata=weeks,
                hovertemplate=hovertemplate,
            ))

            gap = OUTLIER_ROW_GAP * (np.nanmax(P) - np.nanmin(P))
            row = 0
            for method in all_methods:
                color = next(colors)
                group = f"{self.short_name(method)} | {self.age_label(col)}"
                fig.add_trace(
                    go.Scatter(
                        x=x,
                        y=self.estimate(method, col, sex),
                        name=group,
                        legendgroup=group,
                        line_color=color,
                        marker_line_width=0,
                        customdata=weeks,
                        hovertemplate=hovertemplate,
                    )
                )

                # Tygodnie uznane przez filtr za outliery - kropki nad słupkiem,
                # w kolorze metody; ukrywane razem z linią metody w legendzie
                mask = self.outliers(method, col, sex)
                if mask is None or not mask.any():
                    continue
                row += 1
                fig.add_trace(
                    go.Scatter(
                        x=x[mask],
                        y=P[mask] + row * gap,
                        mode='markers',
                        name=f"outliery: {group}",
                        legendgroup=group,
                        showlegend=False,
                        marker=dict(size=2.5, color=color),
                        customdata=np.column_stack([weeks[mask], P[mask]]),
                        hovertemplate=('%{customdata[0]}, tydz. %{customdata[1]}: %{customdata[2]:.5f}'
                                       '<br>outlier<extra>' + group + '</extra>'),
                    )
                )


        fig.update_layout(
            title = f'Time Series - 2000-2026 week by week ({SEX_LABELS[sex]})',
            barmode='stack',
            xaxis_tickangle=-45,
            xaxis_tickformat='d',      # lata bez separatora tysięcy
            xaxis_hoverformat='.2f',
            **self._legend_layout("Metody i grupy wiekowe:")
        )
        return fig

    def generate_excess_plot(self, age_groups, all_methods, sex='b', row_height=260):
        """Excess_t = P_t - LTSC_t na 100 tys. osób, osobny panel dla każdej pary (metoda, grupa wiekowa).

        Styl jak w notebooku sin_ewma_podstawowy: nadwyżka wypełniona na czerwono,
        niedobór na niebiesko, cienka linia na zerze. Panele jednej grupy wiekowej
        mają wspólną skalę Y, żeby wysokości szczytów różnych metod były porównywalne.
        """
        df_filtered = self._prepare(sex)
        x = df_filtered[self.timecol]
        groups = self.effective_age_groups(age_groups)
        methods = self.excess_methods(all_methods)

        panels = [(method, col) for col in groups for method in methods]
        if not panels:
            raise ValueError('Brak metod do wykresu Excess (ORG jest pomijana)')

        excesses = {(m, c): self.excess(m, c, sex) * PER_100K for m, c in panels}

        # Wspólny zakres Y w obrębie grupy wiekowej (różne grupy mają różną zmienność)
        yranges = {}
        for col in groups:
            values = np.concatenate([excesses[(m, col)] for m in methods])
            lo, hi = np.nanmin(values), np.nanmax(values)
            pad = 0.05 * (hi - lo)
            yranges[col] = [lo - pad, hi + pad]

        fig = make_subplots(
            rows=len(panels), cols=1,
            shared_xaxes=True,
            vertical_spacing=min(0.25 / len(panels), 0.08),
            subplot_titles=[f'{self.method_label(m)} | {self.age_label(c)}' for m, c in panels],
        )

        for row, (method, col) in enumerate(panels, start=1):
            excess = excesses[(method, col)]

            # Dwie warstwy przycięte do zera zamiast fill_between(where=...),
            # dzięki czemu przejście przez 0 nie zostawia dziur ani zakładek.
            # Same wypełnienia nie mają podpowiedzi - inaczej każdy tydzień miałby dwie.
            for part, (line, fill) in ((np.maximum(excess, 0), EXCESS_POS_COLORS),
                                       (np.minimum(excess, 0), EXCESS_NEG_COLORS)):
                fig.add_trace(
                    go.Scatter(
                        x=x, y=part,
                        mode='lines', fill='tozeroy',
                        line=dict(width=0.6, color=line), fillcolor=fill,
                        hoverinfo='skip',
                        showlegend=False,
                    ),
                    row=row, col=1,
                )

            # Niewidoczna linia z jedną podpowiedzią na tydzień, w kolorze znaku nadwyżki
            fig.add_trace(
                go.Scatter(
                    x=x, y=excess,
                    mode='lines', line=dict(width=0, color='rgba(0,0,0,0)'),
                    customdata=df_filtered[['Year', 'Week']].to_numpy(),
                    hovertemplate='%{customdata[0]}, tydz. %{customdata[1]}: %{y:+.1f} na 100 tys.<extra></extra>',
                    hoverlabel=dict(bgcolor=np.where(excess >= 0, EXCESS_POS_COLORS[0], EXCESS_NEG_COLORS[0]),
                                    font_color='white'),
                    showlegend=False,
                ),
                row=row, col=1,
            )

            fig.add_hline(y=0, line_width=0.8, line_color='black', row=row, col=1)
            fig.update_yaxes(title_text='Excess [na 100 tys.]', range=yranges[col], row=row, col=1)

        self._notebook_axes(fig, x)
        fig.update_xaxes(dtick=4)

        fig.update_layout(
            title=f'Excess w czasie ({SEX_LABELS[sex]})',
            template='simple_white',
            height=120 + row_height * len(panels),
            hovermode='x',
            margin=dict(t=80, b=40),
        )
        return fig
    #endregion
