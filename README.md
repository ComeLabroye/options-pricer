# Options Pricing Library

A Python library for pricing vanilla options using three numerical methods, with Greeks computation and real market data integration.

Built as part of a computational finance course at Instituto Superior Técnico (Erasmus, CentraleSupélec).

---

## Methods implemented

| Method | European | American |
|---|---|---|
| Binomial (Cox-Ross-Rubinstein) | ✓ | ✓ |
| Finite Differences — Explicit | ✓ | ✓ |
| Finite Differences — Crank-Nicolson | ✓ | ✓ |
| Monte Carlo (with Halton quasi-random sequences) | ✓ | ✗ |

---

## Project structure

```
options-pricer/
├── models/
│   ├── underlying.py       # Underlying asset
│   └── option.py           # Option contract
├── pricers/
│   ├── base.py             # Abstract base class
│   ├── binomial.py         # CRR binomial tree
│   ├── monte_carlo.py      # Monte Carlo with optional Halton sampling
│   └── finite_diff.py      # Explicit and Crank-Nicolson schemes
├── greeks/
│   └── greeks.py           # Numerical Greeks + Black-Scholes analytical formulas
├── market_data/
│   ├── fetch.py            # Historical vol and option chains via yfinance
│   └── implied_vol.py      # Implied volatility inversion (Brent method)
└── notebooks/
    └── demo.ipynb          # End-to-end walkthrough
```

---

## Quick start

```python
from models.underlying import Underlying
from models.option import Option
from pricers.binomial import BinomialPricer
from pricers.monte_carlo import MonteCarloPricer
from pricers.finite_diff import FiniteDifferencePricer
from greeks.greeks import all_greeks

# define the underlying and the option
underlying = Underlying(spot=100, vol=0.3, r=0.06)
option = Option(underlying, strike=100, maturity=1,
                option_type="call", nature="european")

# price with three methods
print(BinomialPricer(M=500).price(option))
print(MonteCarloPricer(P=100000).price(option))
print(FiniteDifferencePricer(Ns=200, Nt=1000, S_star=300, scheme="crank-nicolson").price(option))

# compute Greeks
greeks = all_greeks(option, BinomialPricer(M=500), dS=1.0)
```

---

## Real market data

Historical volatility and option chains are fetched via `yfinance`:

```python
from market_data.fetch import get_underlying, plot_smile_own

# build an Underlying with spot and historical vol from Yahoo Finance
underlying = get_underlying("SPY", r=0.05, period="1y")

# plot the implied volatility smile computed with our own pricer
plot_smile_own("SPY", maturity="2026-09-18", r=0.05)
```

The implied volatility is computed by inverting the binomial pricer numerically using Brent's method — not taken directly from Yahoo Finance — which validates our pricing engine against real market data.

---

## Convergence

All three methods converge to the Black-Scholes analytical solution for European options. Crank-Nicolson reaches the same precision as the explicit scheme with ~50x fewer time steps, consistent with its unconditional stability.

---

## Dependencies

```
numpy
scipy
matplotlib
yfinance
```

Install with:
```
pip install numpy scipy matplotlib yfinance
```

---

## Author

Côme Labroye — [github.com/ComeLabroye](https://github.com/ComeLabroye) — [linkedin.com/in/côme-labroye](https://linkedin.com/in/côme-labroye)

CentraleSupélec / Instituto Superior Técnico
