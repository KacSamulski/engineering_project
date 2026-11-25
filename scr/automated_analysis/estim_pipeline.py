from dataclasses import dataclass
from collections.abc import Callable
import numpy as np

@dataclass
class EstimPipeline:
    """Klasa do tworzenia potoków z funkcji
    i ich egzekucji za jednym zamachem
    """
    name: str | None = None
    denoising: Callable | None = None
    trend: Callable | None = None
    seasonality: Callable | None = None

    def __post_init__(self):
        self.update_methods()

    def update_methods(self):
        """
        Jeśli nie doprecyzowalismy funkcji 
        uzupełniamy jako funkcję identycznościowa
        """
        if self.denoising is None:
            self.denoising = lambda x: np.zeros_like(x, dtype=float)
            self.denoising.tags = []
        if self.trend is None:
            self.trend = lambda x: x
            self.trend.tags = []
        if self.seasonality is None:
            self.seasonality = lambda x: x
            self.seasonality.tags = []

    def rename(self, name: str):
        self.name = name

    def get_denoised(self, series):
        self.update_methods()
        return self.denoising(series)

    def get_trend(self, series):
        self.update_methods()
        if 'no denoising' in self.trend.tags:
            trend = self.trend(series)
            return trend
        else:
            trend = self.trend(self.get_denoised(series))
            return trend

    def get_seasonality(self, series):
        self.update_methods()
        if 'requires detrending' in self.seasonality.tags:
            return self.seasonality(series - self.get_trend(series))
        else:
            return self.seasonality(series)

    def get_B_pred(self, series):
        self.update_methods()
        if 'trend+seasonality' in (self.seasonality.tags):
            #print('using only seasonality')
            return self.get_seasonality(series)
        elif 'trend+seasonality' in (self.trend.tags):
            #print('using only trend')
            return self.get_trend(series)
        else:
            #print('uainf both trend and seasonality')
            return (self.get_trend(series)+self.get_seasonality(series))