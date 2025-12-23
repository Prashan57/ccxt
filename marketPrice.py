import ccxt

def get_market_price(exchange_name, symbol):
    # Create the exchange object
    exchange = getattr(ccxt, exchange_name)()

    try:
        # Fetch ticker information
        ticker = exchange.fetch_ticker(symbol)

        # Get the last traded price
        market_price = ticker['last']

        return market_price
    except ccxt.NetworkError as e:
        print(f"Network error: {e}")
    except ccxt.ExchangeError as e:
        print(f"Exchange error: {e}")

if __name__ == "__main__":
    # Set parameters
    exchange_name = 'binance'
    symbol = 'BTC/USDT'

    # Get market price
    market_price = get_market_price(exchange_name, symbol)

    if market_price:
        print(f"Market price for {symbol}: {market_price}")
