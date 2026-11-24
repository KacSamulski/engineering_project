import numpy as np


def linear(x, a):
    return x*a

def quadratic(x, a,b):
    return x**2*a + x*b

def sine(x, a,b):
    return np.sin(x*a*2*np.pi+b)

trend_functions = {
    linear : [(-1, 1)],
    quadratic: [(-1,1), (-1,1)],
    sine: [(0.25, 0.5), (0,2*np.pi)]
}

class BaselineGenerator:
    def __init__(self, n, trend_functions, seed=None):
        self.n = n
        self.x = np.linspace(0, 1, self.n)
        self.trend_functions = trend_functions
        self.rng = np.random.default_rng(seed)

    def create_trend(self, min_y=0.05, max_y=0.25):
        funcs = list(self.trend_functions.keys())
        current_function = funcs[self.rng.integers(len(funcs))]
        args = [self.rng.uniform(*r) for r in self.trend_functions[current_function]]

        trend_line = current_function(self.x, *args)

        t_min, t_max = trend_line.min(), trend_line.max()
        span = t_max - t_min
        if span < 1e-12:
            return np.full(self.n, (min_y + max_y) / 2.0)

        scaled_trend = (trend_line - t_min) / span * (max_y - min_y) + min_y
        return scaled_trend

    #TODO: dodać tworzenie sezonowości

    
        