import ccxt
import random 
import time 

import os
from dotenv import load_dotenv

#Load environment variables
load_dotenv()

# API
API_KEY=os.getenv("API_KEY")
API_SECRET=os.getenv("API_SECRET")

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

#######################################################
# bot control
bot_running = True

def stop_bot():
    global bot_running
    bot_running = False
    print(" = = == = = = = = = =  Bot Stopped = = = = = == = = = = = =")


########################################################


#Volume Information

#Volume Control Variables
volume_amount_required = 45
time_to_achieve_volume = 300 #5mins

def get_24h_volume():
    ticker = exchange.fetch_ticker(symbol)
    volume = ticker['quoteVolume']
    return volume

def live_volume_watcher():
    start_time = time.time()
    live_volume = get_24h_volume()

    # while time.time() - start_time < time_to_achieve_volume:
    while bot_running:
        live_volume = get_24h_volume()
        print(f"Current 24-hour trading volume for {symbol}: {live_volume} {symbol.split('/')[1]}")
        
        # Generate and consume a sell order
        generate_and_consume_sell_order()

        # Wait for a moment
        time.sleep(5)

        #cancel other orders
        cancel_all_open_orders()

        if live_volume >= volume_amount_required:
            print("----------------Volume achieved----------------")
            stop_bot()

        time.sleep(1)

##########################################################

# Percentage range for random price deviation
random_number = random.uniform(-1.0, 1.0)
price_deviation_percentage = random_number  # 1% deviation from the market price
#generate random numbers for pattern
def generate_random_number():
    my_array = [-1.5,-1.0,1.0,1.5]
    random_number = random.choice(my_array)
    return random_number

# Order amount and type
order_amount = 0.1
order_type = 'limit'  # Use 'market' for market orders

#cancel all non executed open orders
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
            canceled_order = exchange.cancel_order(order['id'],symbol)
            print(f"Canceled order {order['id']}: {canceled_order}")
            print("============== ORDERS CANCELED ==================")
        except ccxt.BaseError as e:
            print(f"Error canceling order {order['id']}: {e}")

def get_market_price():
    ticker = exchange.fetch_ticker(symbol)
    return ticker['last']


def place_sell_order(price):
    print(f"Placing Sell Order at Price: {price}")
    order = exchange.create_limit_sell_order(symbol, order_amount, price)
    print("Sell Order Placed")
    # print(order)
    print("----------------------")
    return order

def place_market_buy_order(price):
    print(f"Placing Market Buy Order at Price: {price}")
    order = exchange.create_limit_buy_order(symbol, order_amount, price)
    print("Market Buy Order Placed")
    # print(order)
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



try:
    while bot_running:
        live_volume_watcher()
        

except KeyboardInterrupt:
    print('Exiting...')