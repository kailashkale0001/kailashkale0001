import logging
import configparser
import pandas as pd
from kiteconnect import KiteConnect, KiteTicker
from collections import deque
import time
import os

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Configuration ---
config = configparser.ConfigParser()

# Get the absolute path of the directory where the script is located
script_dir = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(script_dir, 'config.ini')

try:
    if not os.path.exists(config_path):
        logging.error(f"Error: config.ini not found at {config_path}")
        exit()
    config.read(config_path)
except Exception as e:
    logging.error(f"Error reading {config_path}: {e}")
    exit()

try:
    api_key = config['KITE']['API_KEY']
    api_secret = config['KITE']['API_SECRET']
    access_token = config['KITE']['ACCESS_TOKEN']
    instrument_name = config['TRADING']['INSTRUMENT']
    quantity = int(config['TRADING']['QUANTITY'])
    short_period = int(config['TRADING']['SHORT_PERIOD'])
    long_period = int(config['TRADING']['LONG_PERIOD'])
    exchange = config.get('TRADING', 'EXCHANGE', fallback='NSE') # Default to NSE
except KeyError as e:
    logging.error(f"Error: {e} not found in config.ini. Please check your config file.")
    exit()

if any(val.startswith("YOUR_") for val in [api_key, api_secret, access_token]):
    logging.error("API_KEY, API_SECRET, or ACCESS_TOKEN are not set in config.ini. Please run generate_access_token.py first.")
    exit()

# --- Global variables ---
kite = KiteConnect(api_key=api_key)

try:
    kite.set_access_token(access_token)
except Exception as e:
    logging.error(f"Error setting access token, it might be expired or invalid. Please re-generate it. Error: {e}")
    exit()

# We need to get the instrument token for the trading instrument
instrument_token = None
try:
    logging.info(f"Fetching instruments for exchange: {exchange}")
    instruments = kite.instruments(exchange)
    for instrument in instruments:
        if instrument['tradingsymbol'] == instrument_name:
            instrument_token = instrument['instrument_token']
            logging.info(f"Found instrument token for {instrument_name}: {instrument_token}")
            break
    if not instrument_token:
        logging.error(f"Could not find instrument token for {instrument_name} on exchange {exchange}")
        exit()
except Exception as e:
    logging.error(f"Error fetching instruments or instrument token: {e}")
    exit()

# Deque to store recent prices for calculating SMAs
price_history = deque(maxlen=long_period)
# Position tracking
in_position = False

# --- WebSocket Callbacks ---
def on_ticks(ws, ticks):
    global in_position, price_history
    for tick in ticks:
        if tick['instrument_token'] == instrument_token:
            ltp = tick['last_price']
            logging.info(f"Tick for {instrument_name}: {ltp}")
            price_history.append(ltp)

            # Ensure we have enough data to calculate SMAs
            if len(price_history) == long_period:
                prices = pd.Series(list(price_history))
                # Using .iloc[-1] is not needed with a fresh series, just calculate the mean of the window
                short_sma = prices.rolling(window=short_period).mean().dropna().iloc[-1]
                long_sma = prices.rolling(window=long_period).mean().dropna().iloc[-1]
                logging.info(f"Short SMA: {short_sma:.2f}, Long SMA: {long_sma:.2f}")

                # --- Trading Strategy ---
                # Buy signal: short SMA crosses above long SMA
                if short_sma > long_sma and not in_position:
                    logging.info(f"BUY SIGNAL for {instrument_name}")
                    try:
                        order_id = kite.place_order(
                            tradingsymbol=instrument_name,
                            exchange=exchange,
                            transaction_type=kite.TRANSACTION_TYPE_BUY,
                            quantity=quantity,
                            order_type=kite.ORDER_TYPE_MARKET,
                            product=kite.PRODUCT_MIS,  # Intraday
                            variety=kite.VARIETY_REGULAR
                        )
                        logging.info(f"BUY order placed for {quantity} of {instrument_name}. Order ID: {order_id}")
                        in_position = True
                    except Exception as e:
                        logging.error(f"Error placing BUY order: {e}")

                # Sell signal: short SMA crosses below long SMA
                elif short_sma < long_sma and in_position:
                    logging.info(f"SELL SIGNAL for {instrument_name}")
                    try:
                        order_id = kite.place_order(
                            tradingsymbol=instrument_name,
                            exchange=exchange,
                            transaction_type=kite.TRANSACTION_TYPE_SELL,
                            quantity=quantity,
                            order_type=kite.ORDER_TYPE_MARKET,
                            product=kite.PRODUCT_MIS,  # Intraday
                            variety=kite.VARIETY_REGULAR
                        )
                        logging.info(f"SELL order placed for {quantity} of {instrument_name}. Order ID: {order_id}")
                        in_position = False
                    except Exception as e:
                        logging.error(f"Error placing SELL order: {e}")

def on_connect(ws, response):
    logging.info("WebSocket connected. Subscribing to ticks.")
    ws.subscribe([instrument_token])
    ws.set_mode(ws.MODE_LTP, [instrument_token]) # Use LTP mode for simplicity

def on_close(ws, code, reason):
    logging.warning(f"WebSocket closed. Code: {code}, Reason: {reason}")
    # Consider adding reconnection logic here
    ws.stop()

def on_error(ws, code, reason):
    logging.error(f"WebSocket error. Code: {code}, Reason: {reason}")

def on_reconnect(ws, attempts_count):
    logging.info(f"Reconnecting to WebSocket: attempt {attempts_count}")

def on_noreconnect(ws):
    logging.error("Failed to reconnect to WebSocket after multiple attempts.")


# --- Main ---
if __name__ == "__main__":
    # Initialise KiteTicker
    kws = KiteTicker(api_key, access_token)

    # Assign callbacks
    kws.on_ticks = on_ticks
    kws.on_connect = on_connect
    kws.on_close = on_close
    kws.on_error = on_error
    kws.on_reconnect = on_reconnect
    kws.on_noreconnect = on_noreconnect

    # Start the WebSocket connection in a separate thread
    kws.connect(threaded=True)

    logging.info("Trading bot started. Waiting for market to open and ticks to arrive...")
    logging.info(f"Trading {instrument_name} on {exchange} with quantity {quantity}.")
    logging.info(f"Strategy: {short_period}-period SMA vs {long_period}-period SMA crossover.")

    # Keep the main thread alive and check for WebSocket connection status
    try:
        while True:
            if not kws.is_connected():
                logging.warning("WebSocket is not connected. The bot will not receive ticks.")
            time.sleep(10) # Check connection status every 10 seconds
    except KeyboardInterrupt:
        logging.info("Bot stopped by user.")
        kws.close(code=1000, reason="User initiated stop")

    logging.info("Bot has been shut down.")
