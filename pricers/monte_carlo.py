import numpy as np
from pricers.base import Pricer
from scipy.stats import norm
from scipy.stats.qmc import Halton

class MonteCarloPricer(Pricer):
    def __init__(self, P, quasi_random=True):
        self.P = P
        self.quasi_random = quasi_random
    
    def price(self, option):
            if option.nature == 'american':
                raise NotImplementedError("Monte Carlo non implémenté pour les américaines")

            S0 = option.underlying.spot
            r = option.underlying.r
            sigma = option.underlying.vol
            T = option.maturity
            K = option.strike
            eps = 1 if option.option_type == 'call' else -1

            if self.quasi_random:
                sampler = Halton(d=1, scramble=True)
                U = sampler.random(self.P).flatten()
                Z = norm.ppf(U)
            else:
                Z = np.random.randn(self.P)
            
            ST = S0 * np.exp((r-0.5*sigma**2)*T + sigma*np.sqrt(T)*Z)
            payoffs = np.maximum(0, eps*(ST-K))

            return np.exp(-r*T)*np.mean(payoffs)
    