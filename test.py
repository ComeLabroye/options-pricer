from models.underlying import Underlying
from models.option import Option
from pricers.binomial import BinomialPricer
from greeks.greeks import all_greeks
import numpy as np
import matplotlib.pyplot as plt

underlying_us = Underlying(spot=100, vol=0.3, r=0.06)
option_us = Option(underlying_us, strike=100, maturity=1,
                   option_type="put", nature="american")
pricer = BinomialPricer(M=500)

print(f"Prix put américain : {pricer.price(option_us):.4f}")
g = all_greeks(option_us, pricer, dS=1.0)
print(f"\n{'Greek':<10} {'Numérique':>12}")
print("-" * 25)
for name, val in g.items():
    print(f"{name:<10} {val:>12.6f}")

S_vals = np.linspace(50, 150, 60)
greeks_vs_S = {"delta": [], "gamma": [], "vega": [], "theta": []}

for S in S_vals:
    option_us.underlying.spot = S
    g_S = all_greeks(option_us, pricer, dS=1.0)
    for key in greeks_vs_S:
        greeks_vs_S[key].append(g_S[key])

option_us.underlying.spot = 100

fig, axes = plt.subplots(2, 2, figsize=(12, 8))
fig.suptitle("Greeks en fonction de S — put américain ATM", fontsize=13)

config = [
    ("delta", "steelblue",    (0, 0)),
    ("gamma", "coral",        (0, 1)),
    ("vega",  "seagreen",     (1, 0)),
    ("theta", "mediumpurple", (1, 1)),
]

for name, color, (row, col) in config:
    axes[row, col].plot(S_vals, greeks_vs_S[name], color=color)
    axes[row, col].axvline(x=100, color="black", linestyle="--", alpha=0.5)
    axes[row, col].set_title(name.capitalize())
    axes[row, col].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()