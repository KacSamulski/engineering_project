import pandas as pd 
import numpy as np
from dataclasses import dataclass
import ast

#TODO: dokończyć logikę 

@dataclass
class Analyzer:
    df:pd.DataFrame

    def _fetch_methods(self):
        from scr.estim_methods.baselines import BASELINE_ESTIMATION_METHODS
        from scr.estim_methods.custom import CUSTOM_ESTIMATION_METHODS
        self.baseline_methods = BASELINE_ESTIMATION_METHODS
        self.custom_methods = CUSTOM_ESTIMATION_METHODS

    