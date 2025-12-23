import ccxt
import time
import random
import os
from dotenv import load_dotenv
import pandas as pd
import json

# Load environment variables
load_dotenv()

# API
API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")

# Symbol to trade
symbol = 'DOT/USDT'

# Create an instance of the Bybit exchange class
exchange = ccxt.bybit({
    'apiKey': API_KEY,
    'secret': API_SECRET,
    'enableRateLimit': True,
    'test': True  # Use 'test': False for real trading
})

exchange.set_sandbox_mode(True)

# Initialize an empty DataFrame to store trade and price records
columns = ['Timestamp', 'Type', 'Price', 'Amount', 'Order ID', 'Trade Amount', 'Bid Price', 'Ask Price']
trade_records = pd.DataFrame(columns=columns)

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

# Get market price, bid price, and ask price
def get_market_info():
    ticker = exchange.fetch_ticker(symbol)
    bid_price = ticker['bid']
    ask_price = ticker['ask']
    market_price = ticker['last']
    print(f"Market Price: {market_price}, Bid Price: {bid_price}, Ask Price: {ask_price}")
    return market_price, bid_price, ask_price

# Place sell order
def place_sell_order(price):
    print(f"Placing Sell Order at Price: {price}")
    order = exchange.create_limit_sell_order(symbol, order_amount, price)
    update_trade_records(order, 'Sell', order_amount)
    print("Sell Order Placed")
    print(order)
    print("----------------------")
    return order

# Place market buy order
def place_market_buy_order(price):
    print(f"Placing Market Buy Order at Price: {price}")
    order = exchange.create_limit_buy_order(symbol, order_amount, price)
    update_trade_records(order, 'Buy', order_amount)
    print("Market Buy Order Placed")
    print(order)
    print("----------------------")

# Generate and consume a sell order
def generate_and_consume_sell_order():
    # Generate a random sell order
    market_price, bid_price, ask_price = get_market_info()
    random_number_used_for_deviation = generate_random_number()
    sell_price = market_price * (1.0 + random_number_used_for_deviation / 100.0)
    print(f"============== Random Number used for Deviation is: {random_number_used_for_deviation} ===============")
    sell_order = place_sell_order(sell_price)

    time.sleep(2)

    # Place a corresponding market buy order using the same price
    place_market_buy_order(sell_price)

# Functions to update and save trade records
def update_trade_records(order, order_type, amount):
    timestamp = pd.to_datetime('today')
    order_id = order['id']

    # Fetch filled orders to get the trade details
    filled_orders = exchange.fetch_my_trades(symbol, since=exchange.milliseconds() - 86400000)

    for filled_order in filled_orders:
        # Check if filled_order is a string (JSON response)
        if isinstance(filled_order, str):
            filled_order = json.loads(filled_order)

        # Ensure 'order' key is present and it is a dictionary
        if 'order' in filled_order and isinstance(filled_order['order'], dict):
            # Access the 'id' key safely
            if filled_order['order'].get('id') == order_id:
                trade_price = filled_order['price']
                trade_amount = filled_order['amount']
                break
    else:
        # If no matching filled order found, use the order values
        trade_price = order.get('price', None)
        trade_amount = order.get('amount', None)

    # Get market, bid, and ask prices
    market_price, bid_price, ask_price = get_market_info()

    # Append trade records to the DataFrame
    trade_records.loc[len(trade_records)] = [timestamp, order_type, trade_price, trade_amount, order_id, amount, bid_price, ask_price]

    # Print trade information in the terminal
    print(f"Timestamp: {timestamp}, Type: {order_type}, Trade Price: {trade_price}, Trade Amount: {trade_amount}, Order ID: {order_id}, Amount: {amount}, Bid Price: {bid_price}, Ask Price: {ask_price}")

# Save trade records to CSV
def save_trade_records_to_csv():
    trade_records.to_csv('trade_records.csv', index=False)

# Main loop
try:
    while True:
        # Generate and consume a sell order
        generate_and_consume_sell_order()

        # Wait for a moment
        time.sleep(5)

        # Cancel other orders
        cancel_all_open_orders()

        # Save trade records to CSV
        save_trade_records_to_csv()

except KeyboardInterrupt:
    print('Exiting...')

# Display the trade records DataFrame
print(trade_records)
