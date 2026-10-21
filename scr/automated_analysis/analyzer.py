import pandas as pd 
import numpy as np
from dataclasses import dataclass
import plotly.graph_objects as go
import ast
from preprocessing.unify_timeaxis import include_weeks_in_years

#TODO: dokończyć logikę 

@dataclass
class Analyzer:
    df:pd.DataFrame
    timecol:str = "Year/Week"

    def _fetch_methods(self):
        from scr.estim_methods.baselines import BASELINE_ESTIMATION_METHODS
        from scr.estim_methods.custom import CUSTOM_ESTIMATION_METHODS
        self.baseline_methods = BASELINE_ESTIMATION_METHODS
        self.custom_methods = CUSTOM_ESTIMATION_METHODS

    def generate_plot(self, age_groups, all_methods):
        self._fetch_methods()
        age_groups_copy = []
        age_groups_copy[:] = age_groups[:]

        df_filtered = self.df.copy()

        df_filtered = include_weeks_in_years(df=df_filtered)

        if "Total.1" in age_groups_copy and len(age_groups_copy) != 1:
            age_groups_copy.remove("Total.1")


        df_filtered = df_filtered[[self.timecol]+age_groups_copy]

        df_filtered = df_filtered.sort_values(self.timecol)

        fig = go.Figure()

        for col in age_groups_copy:
            fig.add_trace(go.Bar(
                x=df_filtered[self.timecol],
                y=df_filtered[col],
                name=col,
                marker_line_width=0
            ))

            for method in all_methods:
                if method in self.baseline_methods:
                    curr_method = self.baseline_methods[method]
                else:
                    curr_method = self.custom_methods[method]

                fig.add_trace(
                    go.Scatter(
                        x=df_filtered[self.timecol],
                        y=curr_method(df_filtered[col].to_numpy(copy=True)),
                        name=f"Metoda: {method}, Grupa: {col}",
                        marker_line_width=0
                    )
                )


        fig.update_layout(
        title = 'Time Series - 2000-2026 week by week',
            barmode='stack',
            xaxis_tickangle=-45,

            #vibecoded legend

            # 1. Wymuszenie dodatkowego miejsca na dole płótna (b = bottom margin)
            margin=dict(b=120), 
            
            # 2. Wypchnięcie legendy poza obszar wykresu
            legend=dict(
                orientation="h",
                yanchor="top",     # Zaczepiamy za GÓRNĄ krawędź legendy...
                y=-0.25,           # ...i spychamy ją poniżej osi X
                xanchor="center",
                x=0.5,
                title_text="Metody i grupy wiekowe:",
                font=dict(size=10)
            )
        )
        return fig