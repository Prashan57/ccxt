import ccxt
import time
import random

import os
from dotenv import load_dotenv

#Load environment variables
load_dotenv()

# API
API_KEY=os.getenv("API_KEY")
API_SECRET=os.getenv("API_SECRET")

# Symbol to trade
symbol = 'DOT/USDT'

# Percentage range for random price deviation
price_deviation_percentage = 1.0  # 1% deviation from the market price

# Order amount and type
order_amount = 0.001
order_type = 'limit'  # Use 'market' for market orders

# Create an instance of the Bybit exchange class
exchange = ccxt.bybit({
    'apiKey': API_KEY,
    'secret': API_SECRET,
    'enableRateLimit': True,
    'test': True  # Use 'test': False for real trading
})

exchange.set_sandbox_mode(True)

def get_market_price():
    ticker = exchange.fetch_ticker(symbol)
    return ticker['last']

def place_buy_order():
    market_price = get_market_price()
    buy_price = market_price * (1.0 - price_deviation_percentage / 100.0)
    print(f"Placing Buy Order at Random Price: {buy_price}")
    order = exchange.create_limit_buy_order(symbol, order_amount, buy_price)
    print("Buy Order Placed")
    print(order)
    print("----------------------")

def place_sell_order():
    market_price = get_market_price()
    sell_price = market_price * (1.0 + price_deviation_percentage / 100.0)
    print(f"Placing Sell Order at Random Price: {sell_price}")
    order = exchange.create_limit_sell_order(symbol, order_amount, sell_price)
    print("Sell Order Placed")
    print(order)
    print("----------------------")

try:
    while True:
        # Place a buy order
        place_buy_order()

        # Wait for a moment
        time.sleep(10)

        # Place a sell order
        place_sell_order()

        # Wait for a moment
        time.sleep(10)

except KeyboardInterrupt:
    print('Exiting...')
