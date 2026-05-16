from scipy.optimize import brentq
import numpy as np

def implied_vol(option, market_price, pricer, vol_min=1e-6, vol_max=5.0):
    def objective(sigma):
        option.underlying.vol = sigma
        return pricer.price(option) - market_price
    try:
        return brentq(objective, vol_min, vol_max)
    except ValueError:
        return np.nan