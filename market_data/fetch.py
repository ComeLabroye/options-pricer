import yfinance as yf
import numpy as np
from models.underlying import Underlying
from models.option import Option
import matplotlib.pyplot as plt
from market_data.implied_vol import implied_vol as compute_iv
from pricers.binomial import BinomialPricer


def get_underlying(ticker_symbol, r, period="1y"):
    ticker = yf.Ticker(ticker_symbol)
    close = ticker.history(period=period)["Close"]
    log_returns = np.log(close/close.shift(1)).dropna()
    sigma = log_returns.std() * np.sqrt(252)
    spot = close.iloc[-1]
    return Underlying(spot=spot, vol=sigma, r=r)

def get_option_chain(ticker_symbol, maturity):
    ticker = yf.Ticker(ticker_symbol)
    chain = ticker.option_chain(maturity)
    puts = chain.puts[["strike", "lastPrice", "impliedVolatility"]].copy()
    calls = chain.calls[["strike", "lastPrice", "impliedVolatility"]].copy()
    return puts, calls

def get_available_maturities(ticker_symbol):
    ticker = yf.Ticker(ticker_symbol)
    return ticker.options

def plot_smile(ticker_symbol, maturity):
    puts, calls = get_option_chain(ticker_symbol, maturity)
    
    # on filtre les lignes avec vol implicite nulle ou aberrante
    puts = puts[(puts["impliedVolatility"] > 0.01) & (puts["lastPrice"] > 0.1)]
    calls = calls[(calls["impliedVolatility"] > 0.01) & (calls["lastPrice"] > 0.1)]
    
    spot = get_underlying(ticker_symbol, r=0.05).spot
    puts = puts[puts["strike"] < spot]
    calls = calls[calls["strike"] > spot]

    plt.figure(figsize=(10, 5))
    plt.plot(puts["strike"], puts["impliedVolatility"], 'o-', 
             color="steelblue", label="puts", markersize=3)
    plt.plot(calls["strike"], calls["impliedVolatility"], 'o-', 
             color="coral", label="calls", markersize=3)
    plt.axvline(x=get_underlying(ticker_symbol, r=0.05).spot, 
                color="black", linestyle="--", label="spot actuel")
    plt.xlabel("Strike")
    plt.ylabel("Vol implicite")
    plt.title(f"Smile de volatilité — {ticker_symbol} — maturité {maturity}")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

def plot_smile_own(ticker_symbol, maturity, r=0.05):
    underlying = get_underlying(ticker_symbol, r=r)
    spot = underlying.spot
    puts, calls = get_option_chain(ticker_symbol, maturity)
    puts = puts[puts["strike"] < spot]
    calls = calls[calls["strike"] > spot]
    pricer = BinomialPricer(M=100)

    iv_puts, iv_calls = [], []
    for _, row in puts.iterrows():
        opt = Option(Underlying(spot=spot, vol=0.2, r=r),
                     strike=row["strike"], maturity=0.33,
                     option_type="put", nature="european")
        iv_puts.append(compute_iv(opt, row["lastPrice"], pricer))

    for _, row in calls.iterrows():
        opt = Option(Underlying(spot=spot, vol=0.2, r=r),
                     strike=row["strike"], maturity=0.33,
                     option_type="call", nature="european")
        iv_calls.append(compute_iv(opt, row["lastPrice"], pricer))

    plt.figure(figsize=(10, 5))
    plt.plot(puts["strike"].values, iv_puts, 'o-', color="steelblue",
             label="puts", markersize=3)
    plt.plot(calls["strike"].values, iv_calls, 'o-', color="coral",
             label="calls", markersize=3)
    plt.axvline(x=spot, color="black", linestyle="--", label="spot actuel")
    plt.xlabel("Strike")
    plt.ylabel("Vol implicite (calculée)")
    plt.title(f"Smile — {ticker_symbol} — {maturity} — vol implicite maison")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.show()