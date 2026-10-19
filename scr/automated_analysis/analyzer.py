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
        from estim_methods.baselines import BASELINE_ESTIMATION_METHODS
        from estim_methods.custom import CUSTOM_ESTIMATION_METHODS
        self.baseline_methods = BASELINE_ESTIMATION_METHODS
        self.custom_methods = CUSTOM_ESTIMATION_METHODS

    def generate_plot(self, age_groups, all_methods):
        df_filtered = self.df.copy()

        df_filtered = include_weeks_in_years(df=df_filtered)

        df_filtered = df_filtered[[self.timecol]+age_groups]

        fig = go.Figure()
        for col in age_groups:
            fig.add_trace(go.Bar(
                x=df_filtered[self.timecol],
                y=df_filtered[col],
                name=col,
                marker_line_width=0
            ))

        

        fig.update_layout(
            title = 'Time Series - 2000-2026 week by week (Both sexes)',
            barmode='stack',
            xaxis_tickangle=-45 
        )
        return fig