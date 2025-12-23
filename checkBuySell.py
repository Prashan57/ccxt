import ccxt
import time
import pandas as pd

import os
from dotenv import load_dotenv

#Load environment variables
load_dotenv()

# API
API_KEY=os.getenv("API_KEY")
API_SECRET=os.getenv("API_SECRET")

# Symbol to trade
symbol = 'DOT/USDT'

# Percentage threshold for buy and sell conditions
buy_threshold_percentage = 1.0
sell_threshold_percentage = 1.0

# Order amount and type
order_amount = 0.001

# Create an instance of the Bybit exchange class
exchange = ccxt.bybit({
    'apiKey': API_KEY,
    'secret': API_SECRET,
    'enableRateLimit': True,
    'test': True  # Use 'test': False for real trading
})

exchange.set_sandbox_mode(True)

# Variables for tracking profit and loss
total_profit_loss = 0.0
transaction_records = []

def get_market_price():
    ticker = exchange.fetch_ticker(symbol)
    return ticker['last']

def get_open_orders():
    return exchange.fetch_open_orders(symbol)

def place_limit_buy_order(price):
    print(f"Placing Limit Buy Order at Price: {price}")
    order = exchange.create_limit_buy_order(symbol, order_amount, price)
    print("Limit Buy Order Placed")
    print(order)
    print("----------------------")
    return order

def place_limit_sell_order(price):
    print(f"Placing Limit Sell Order at Price: {price}")
    order = exchange.create_limit_sell_order(symbol, order_amount, price)
    print("Limit Sell Order Placed")
    print(order)
    print("----------------------")
    return order

def cancel_order(order_id):
    print(f"Cancelling Order ID: {order_id}")
    exchange.cancel_order(order_id, symbol=symbol)
    print(f"Order ID {order_id} Cancelled")
    print("----------------------")

def execute_buy_action(market_price, existing_sell_orders):
    try:
        for order in existing_sell_orders:
            # Check if there is any eligible sell order below 1% of the market price
            if order['price'] < market_price * (1.0 - buy_threshold_percentage / 100.0):
                # Buy at the best eligible sell order price
                buy_price = order['price']
                buy_order = place_limit_buy_order(buy_price)

                # Calculate profit/loss for the transaction
                profit_loss = (market_price - buy_price) * order_amount
                print(f"Transaction Profit/Loss: {profit_loss}")
                # Update total profit/loss
                global total_profit_loss
                total_profit_loss += profit_loss

                # Record the transaction
                transaction_records.append({
                    'type': 'buy',
                    'price': buy_price,
                    'amount': order_amount,
                    'profit_loss': profit_loss
                })

                # Check if the sell order is still open before attempting to cancel
                if order['status'] == 'open':
                    # Cancel the corresponding sell order
                    cancel_order(order['id'])
    except Exception as e:
        print(f"Error in execute_buy_action: {e}")


def execute_sell_action(market_price, existing_buy_orders):
    try:
        for order in existing_buy_orders:
            # Check if there is any eligible buy order above 1% of the market price
            if order['price'] > market_price * (1.0 + sell_threshold_percentage / 100.0):
                # Sell at the best eligible buy order price
                sell_price = order['price']
                sell_order = place_limit_sell_order(sell_price)

                # Calculate profit/loss for the transaction
                profit_loss = (sell_price - market_price) * order_amount
                print(f"Transaction Profit/Loss: {profit_loss}")
                # Update total profit/loss
                global total_profit_loss
                total_profit_loss += profit_loss

                # Record the transaction
                transaction_records.append({
                    'type': 'sell',
                    'price': sell_price,
                    'amount': order_amount,
                    'profit_loss': profit_loss
                })

                # Cancel the corresponding buy order
                cancel_order(order['id'])
    except Exception as e:
        print(f"Error in execute_sell_action: {e}")

def check_and_execute_orders():
    try:
        market_price = get_market_price()

        print(f"Market Price: {market_price}")

        # Fetch open orders
        open_orders = get_open_orders()

        # Convert open orders to a Pandas DataFrame for better organization
        df_open_orders = pd.DataFrame(open_orders)

        print("Open Orders:")
        print(df_open_orders)

        # Execute buy action if conditions are met
        execute_buy_action(market_price, df_open_orders.to_dict('records'))

        # Execute sell action if conditions are met
        execute_sell_action(market_price, df_open_orders.to_dict('records'))

    except Exception as e:
        print(f"Error in check_and_execute_orders: {e}")


def display_summary():
    print(f"Total Profit/Loss: {total_profit_loss}")
    print("Transaction Records:")
    for record in transaction_records:
        print(record)

try:
    while True:
        # Check and execute orders based on the conditions
        check_and_execute_orders()

        # Wait for a moment
        time.sleep(10)

except KeyboardInterrupt:
    print('Exiting...')
    # Display the summary of total profit/loss and transaction records before exiting
    display_summary()
