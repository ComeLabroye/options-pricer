from pricers.base import Pricer
import numpy as np

class FiniteDifferencePricer(Pricer):
    def __init__(self, Ns, Nt, S_star, scheme="explicit"):
        self.Ns = Ns
        self.Nt = Nt
        self.S_star = S_star
        self.scheme = scheme

    def price(self, option):
        S_0 = option.underlying.spot
        r = option.underlying.r
        sigma = option.underlying.vol
        K = option.strike
        T = option.maturity
        option_type = option.option_type
        nature = option.nature
        Ns, Nt, S_star = self.Ns, self.Nt, self.S_star
        eps = 1 if option_type == "call" else -1
        hs, ht = S_star / Ns, T / Nt

        U = np.zeros((Nt + 1, Ns + 1))

        for i in range(Ns + 1):
            U[0][i] = max(0, eps * (i * hs - K))

        for j in range(Nt + 1):
            tau = j * ht
            if option_type == "call":
                U[j][0] = 0
                U[j][Ns] = S_star - K * np.exp(-r * (T - tau))
            else:
                U[j][0] = K * np.exp(-r * (T - tau))
                U[j][Ns] = 0

        if self.scheme == "explicit":
            for j in range(Nt):
                for i in range(1, Ns):
                    U[j+1][i] = (U[j][i-1] * 0.5*ht*(sigma**2*i**2 - r*i) +
                                 U[j][i]   * (1 - sigma**2*i**2*ht - r*ht) +
                                 U[j][i+1] * 0.5*ht*(sigma**2*i**2 + r*i))
                    if nature == "american":
                        U[j+1][i] = max(U[j+1][i], max(0, eps * (i*hs - K)))

        elif self.scheme == "crank-nicolson":
            for j in range(Nt):
                a = np.zeros(Ns - 1)
                b = np.zeros(Ns - 1)
                c = np.zeros(Ns - 1)
                rhs = np.zeros(Ns - 1)

                for idx, i in enumerate(range(1, Ns)):
                    a[idx] = -0.25 * ht * (sigma**2 * i**2 - r*i)
                    b[idx] =  1 + 0.5 * ht * (sigma**2 * i**2 + r)
                    c[idx] = -0.25 * ht * (sigma**2 * i**2 + r*i)

                    rhs[idx] = (U[j][i-1] * 0.25*ht*(sigma**2*i**2 - r*i) +
                                U[j][i]   * (1 - 0.5*ht*(sigma**2*i**2 + r)) +
                                U[j][i+1] * 0.25*ht*(sigma**2*i**2 + r*i))

                rhs[0]  -= a[0]  * U[j+1][0]
                rhs[-1] -= c[-1] * U[j+1][Ns]

                A = np.diag(b) + np.diag(a[1:], -1) + np.diag(c[:-1], 1)
                U[j+1][1:Ns] = np.linalg.solve(A, rhs)

                if nature == "american":
                    for i in range(1, Ns):
                        U[j+1][i] = max(U[j+1][i], max(0, eps * (i*hs - K)))

        i0 = int(S_0 / hs)
        weight = (S_0 - i0 * hs) / hs
        return U[Nt][i0] * (1 - weight) + U[Nt][i0 + 1] * weight