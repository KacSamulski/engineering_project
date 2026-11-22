from dataclasses import dataclass
from collections.abc import Callable

@dataclass
class EstimPipeline:
    name: str | None = None
    denoising: Callable | None = None
    trend: Callable | None = None
    seasonality: Callable | None = None

    def __post_init__(self):
        self.update_methods()

    def update_methods(self):
        if self.denoising is None:
            self.denoising = lambda x: x
        if self.trend is None:
            self.trend = lambda x: x
        if self.seasonality is None:
            self.seasonality = lambda x: x

    def rename(self, name: str):
        self.name = name

    def get_denoised(self, series):
        return self.denoising(series)

    def get_trend(self, series):
        if 'no denoising' in self.trend.tags:
            trend = self.trend(series)
            return trend
        else:
            trend = self.trend(self.get_denoised(series))
            return trend

    def get_seasonality(self, series):
        if 'requires detrending' in self.seasonality.tags:
            return self.seasonality(series - self.get_trend())
        else:
            return self.seasonality(series)