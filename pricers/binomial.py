import numpy as np
from pricers.base import Pricer

def _spot(S_init, j, i, u, d):
    return S_init*(u**j)*(d**(i-j))

def _payoff(signe, Spot, Strike):
    return max(0, signe*(Spot-Strike))


class BinomialPricer(Pricer):
    def __init__(self, M):
        self.M = M

    def price(self, option):
        S_0 = option.underlying.spot
        sigma = option.underlying.vol
        r = option.underlying.r
        K = option.strike
        T = option.maturity
        option_type = option.option_type
        nature = option.nature
        M = self.M

        h_t = T/M
        beta = 0.5 * (np.exp(-r*h_t) + np.exp(r*h_t+h_t*sigma**2))
        u = beta + (beta**2-1)**0.5
        d = beta - (beta**2-1)**0.5
        p = (np.exp(r*h_t)-d)/(u-d)

        V = [[] for _ in range(M+1)]
        for i in range(M+1):
           V[i] = [0 for _ in range(i+1)]

        epsilon = 1
        if option_type == 'put':
            epsilon = -1

        for j in range(M+1):
            V[M][j] = _payoff(epsilon, _spot(S_0, j, M, u, d), K)

        if nature == 'european':
            for i in range(M-1, -1, -1):      
                for j in range(i+1):           
                    V[i][j] = np.exp(-r*h_t) * (p*V[i+1][j+1] + (1-p)*V[i+1][j])

        elif nature == 'american':
            for i in range(M-1, -1, -1):      
                for j in range(i+1):           
                    V[i][j] = max(np.exp(-r*h_t) * (p*V[i+1][j+1] + (1-p)*V[i+1][j]),
                    _payoff(epsilon, _spot(S_0, j, i, u, d), K))


        V_bis = [[float(x) for x in sublist] for sublist in V]
        return V_bis[0][0]