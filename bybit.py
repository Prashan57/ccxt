import ccxt
import time
import os
from dotenv import load_dotenv

#Load environment variables
load_dotenv()

# API
API_KEY=os.getenv("API_KEY")
API_SECRET=os.getenv("API_SECRET")

bybit = ccxt.bybit({
    'enableRateLimit': True,
    'apiKey': API_KEY,
    'secret': API_SECRET,
    'test': True, # testnet
})

bybit.set_sandbox_mode(True)

symbol = 'BTC/USDT'
order_amount = 0.001
spread = 0.01
orderbook_depth = 5
interval = 15 

def get_orderbook():
    orderbook = bybit.fetch_order_book(symbol,orderbook_depth)
    
    bids = orderbook['bids']
    asks = orderbook['asks']
    return bids, asks

def calculate(bids,asks):
    if len(bids)==0:
        highest_bid_from_orderbook=bybit.fetch_trades(symbol)[0]['price']
    else:
        highest_bid_from_orderbook=bids[0][0]
        
    if len(asks)==0:
        lowest_ask_from_orderbook=bybit.fetch_trades(symbol)[0]['price']
    else:
        lowest_ask_from_orderbook=asks[0][0]
        
    mid_price = (highest_bid_from_orderbook+lowest_ask_from_orderbook)/2    
    bid_price = mid_price-(mid_price*spread)
    ask_price = mid_price+(mid_price*spread)
    
    return bid_price, ask_price

def place_order(bid_price,ask_price):
    bid=bybit.create_limit_buy_order(symbol,order_amount,bid_price)
    ask=bybit.create_limit_sell_order(symbol,order_amount,ask_price)
    print('Order Placed')
    print('Bid Price: ',bid_price)
    print('Ask Price: ',ask_price)
    print('Bid Order ID: ',bid['id'])
    print('Ask Order ID: ',ask['id'])
    print('---------------------------------')

def cancel_order():
    bybit.cancel_all_orders(symbol)
    
try:
    while True:
        bids,asks=get_orderbook()
        bid_price, ask_price = calculate(bids,asks)
        place_order(bid_price,ask_price)
        time.sleep(interval)
        if bybit.fetch_open_orders(symbol):
            cancel_order()
            print('Order Cancelled')
            print('---------------------------------')
except KeyboardInterrupt:
    print('Exiting....')
    cancel_order()
