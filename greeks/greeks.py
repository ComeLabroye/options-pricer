import numpy as np
from scipy.stats import norm

def delta(option, pricer, dS=0.01):
    S = option.underlying.spot
    option.underlying.spot = S + dS
    V_up = pricer.price(option)
    option.underlying.spot = S - dS
    V_down = pricer.price(option)
    option.underlying.spot = S
    return (V_up - V_down) / (2 * dS)

def gamma(option, pricer, dS=0.01):
    S = option.underlying.spot
    V = pricer.price(option)
    option.underlying.spot = S + dS
    V_up = pricer.price(option)
    option.underlying.spot = S - dS
    V_down = pricer.price(option)
    option.underlying.spot = S
    return (V_up - 2*V + V_down) / (dS**2)

def vega(option, pricer, dsigma=0.001):
    sigma = option.underlying.vol
    option.underlying.vol = sigma + dsigma
    V_up = pricer.price(option)
    option.underlying.vol = sigma - dsigma
    V_down = pricer.price(option)
    option.underlying.vol = sigma
    return (V_up - V_down) / (2 * dsigma)

def theta(option, pricer, dT=1/365):
    T = option.maturity
    if T <= dT:
        return np.nan
    V = pricer.price(option)
    option.maturity = T - dT
    V_down = pricer.price(option)
    option.maturity = T
    return (V_down - V) / dT

def rho(option, pricer, dr=0.0001):
    r = option.underlying.r
    option.underlying.r = r + dr
    V_up = pricer.price(option)
    option.underlying.r = r - dr
    V_down = pricer.price(option)
    option.underlying.r = r
    return (V_up - V_down) / (2 * dr)

def all_greeks(option, pricer, dS=1.0, dsigma=0.001, dT=1/365, dr=0.0001):
    return {
        "delta": delta(option, pricer, dS=dS),
        "gamma": gamma(option, pricer, dS=dS),
        "vega":  vega(option, pricer, dsigma=dsigma),
        "theta": theta(option, pricer, dT=dT),
        "rho":   rho(option, pricer, dr=dr),
    }

# formules analytiques BS pour validation (européennes uniquement)
def _d1_d2(S, K, T, r, sigma):
    d1 = (np.log(S/K) + (r + 0.5*sigma**2)*T) / (sigma*np.sqrt(T))
    d2 = d1 - sigma*np.sqrt(T)
    return d1, d2

def bs_delta(option):
    S, K, T, r, sigma = (option.underlying.spot, option.strike, option.maturity,
                         option.underlying.r, option.underlying.vol)
    d1, _ = _d1_d2(S, K, T, r, sigma)
    if option.option_type == "call":
        return norm.cdf(d1)
    return norm.cdf(d1) - 1

def bs_gamma(option):
    S, K, T, r, sigma = (option.underlying.spot, option.strike, option.maturity,
                         option.underlying.r, option.underlying.vol)
    d1, _ = _d1_d2(S, K, T, r, sigma)
    return norm.pdf(d1) / (S * sigma * np.sqrt(T))

def bs_vega(option):
    S, K, T, r, sigma = (option.underlying.spot, option.strike, option.maturity,
                         option.underlying.r, option.underlying.vol)
    d1, _ = _d1_d2(S, K, T, r, sigma)
    return S * norm.pdf(d1) * np.sqrt(T)

def bs_theta(option):
    S, K, T, r, sigma = (option.underlying.spot, option.strike, option.maturity,
                         option.underlying.r, option.underlying.vol)
    d1, d2 = _d1_d2(S, K, T, r, sigma)
    term = -S * norm.pdf(d1) * sigma / (2 * np.sqrt(T))
    if option.option_type == "call":
        return term - r * K * np.exp(-r*T) * norm.cdf(d2)
    return term + r * K * np.exp(-r*T) * norm.cdf(-d2)

def bs_rho(option):
    S, K, T, r, sigma = (option.underlying.spot, option.strike, option.maturity,
                         option.underlying.r, option.underlying.vol)
    _, d2 = _d1_d2(S, K, T, r, sigma)
    if option.option_type == "call":
        return K * T * np.exp(-r*T) * norm.cdf(d2)
    return -K * T * np.exp(-r*T) * norm.cdf(-d2)