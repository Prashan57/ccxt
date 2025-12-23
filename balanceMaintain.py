import ccxt
import time
import random

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API
API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")

# Symbol to trade
symbol = 'DOT/USDT'

# Percentage range for random price deviation
random_number = random.uniform(-1.0, 1.0)
price_deviation_percentage = random_number  # 1% deviation from the market price

# Generate random numbers for pattern
def generate_random_number():
    my_array = [-1.5, -1.0, 1.0, 1.5]
    random_number = random.choice(my_array)
    return random_number

# Order amount and type
order_amount = 0.1
order_type = 'limit'  # Use 'market' for market orders

# Balance maintenance parameters
desired_balance = 1000.0  # Desired balance in USDT
balance_tolerance = 10.0  # Tolerance range for balance maintenance

# Create an instance of the Bybit exchange class
exchange = ccxt.bybit({
    'apiKey': API_KEY,
    'secret': API_SECRET,
    'enableRateLimit': True,
    'test': True  # Use 'test': False for real trading
})

exchange.set_sandbox_mode(True)

# Cancel all non-executed open orders
def cancel_all_open_orders():
    print("========================order called=============")
    # Fetch open orders
    open_orders = exchange.fetch_open_orders(symbol=symbol)
    print(open_orders)

    # Cancel all open orders
    for order in open_orders:
        try:
            # Cancel the order
            print("============== ORDERS CANCELED ==================")
            canceled_order = exchange.cancel_order(order['id'], symbol)
            print(f"Canceled order {order['id']}: {canceled_order}")
            print("============== ORDERS CANCELED ==================")
        except ccxt.BaseError as e:
            print(f"Error canceling order {order['id']}: {e}")

def get_market_price():
    ticker = exchange.fetch_ticker(symbol)
    return ticker['last']

def get_account_balance():
    balance_info = exchange.fetch_balance()
    return balance_info['total']['USDT']

def place_sell_order(price):
    print(f"Placing Sell Order at Price: {price}")
    order = exchange.create_limit_sell_order(symbol, order_amount, price)
    print("Sell Order Placed")
    print(order)
    print("----------------------")
    return order

def place_market_buy_order(price):
    print(f"Placing Market Buy Order at Price: {price}")
    order = exchange.create_limit_buy_order(symbol, order_amount, price)
    print("Market Buy Order Placed")
    print(order)
    print("----------------------")

def generate_and_consume_sell_order():
    # Generate a random sell order
    market_price = get_market_price()
    random_number_used_for_deviation = generate_random_number()
    sell_price = market_price * (1.0 + random_number_used_for_deviation / 100.0)
    print(f"============== Random Number used for Deviation is: {random_number_used_for_deviation} ===============")
    sell_order = place_sell_order(sell_price)

    time.sleep(2)

    # Place a corresponding market buy order using the same price
    place_market_buy_order(sell_price)

def maintain_balance():
    current_balance = get_account_balance()
    balance_difference = current_balance - desired_balance

    if abs(balance_difference) > balance_tolerance:
        # Adjust the balance by placing a market order
        order_price = get_market_price()
        if balance_difference > 0:
            # Need to sell to reduce balance
            place_sell_order(order_price)
        else:
            # Need to buy to increase balance
            place_market_buy_order(order_price)

try:
    while True:
        # Generate and consume a sell order
        generate_and_consume_sell_order()

        # Maintain balance
        maintain_balance()

        # Wait for a moment
        time.sleep(5)

        # Cancel other orders
        cancel_all_open_orders()

except KeyboardInterrupt:
    print('Exiting...')
