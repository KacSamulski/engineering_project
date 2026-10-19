import pandas as pd
import numpy as np
import pywt
from scipy.optimize import curve_fit

# ========================================================================
# NOTE:KIEDY DODAJESZ JAKĄŚ METODĘ UŻYJ @register_method('nazwa metody')
# Dzięki temu automatycznie mamy spis tego co jest napisane 
# co przyda się do automatycznej analizy
# ========================================================================

#region ===== methods-registry ======
CUSTOM_ESTIMATION_METHODS = {}

def register_method(display_name):
    def decorator(func):
        CUSTOM_ESTIMATION_METHODS[display_name] = func
        return func
    return decorator
#endregion

