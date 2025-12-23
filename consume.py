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
order_amount = 2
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

def place_sell_order(price):
    print(f"Placing Sell Order at Price: {price}")
    order = exchange.create_limit_sell_order(symbol, order_amount, price)
    print("Sell Order Placed")
    print(order)
    print("----------------------")

def fetch_open_sell_orders():
    # Fetch all open orders
    open_orders = exchange.fetch_open_orders(symbol)

    # Filter open sell orders
    sell_orders = [order for order in open_orders if order['side'] == 'sell']
    return sell_orders

def consume_order(order_id):
    # Cancel the specified order
    exchange.cancel_order(order_id, symbol=symbol)
    print(f"Order {order_id} Consumed")
    print("----------------------")

def consume_sell_order():
    # Fetch open sell orders
    open_sell_orders = fetch_open_sell_orders()

    if len(open_sell_orders) > 0:
        # Consume the first sell order
        order_to_consume = open_sell_orders[0]
        consume_order(order_to_consume['id'])
    else:
        print("No open sell orders to consume")

def generate_and_consume_sell_order():
    # Generate a random sell order
    market_price = get_market_price()
    sell_price = market_price * (1.0 + price_deviation_percentage / 100.0)
    place_sell_order(sell_price)
    time.sleep(10)
    # Consume the generated sell order
    consume_sell_order()

try:
    while True:
        # Generate and consume a sell order
        generate_and_consume_sell_order()

        # Wait for a moment
        time.sleep(5)

except KeyboardInterrupt:
    print('Exiting...')
