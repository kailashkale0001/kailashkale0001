import configparser
from kiteconnect import KiteConnect
import logging
import os

logging.basicConfig(level=logging.INFO)

# Create a configparser object
config = configparser.ConfigParser()

# Get the absolute path of the directory where the script is located
script_dir = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(script_dir, 'config.ini')

# Read the config.ini file
try:
    if not os.path.exists(config_path):
        logging.error(f"Error: config.ini not found at {config_path}")
        exit()
    config.read(config_path)
except Exception as e:
    logging.error(f"Error reading {config_path}: {e}")
    exit()

# Get the API key and secret from the config file
try:
    api_key = config['KITE']['API_KEY']
    api_secret = config['KITE']['API_SECRET']
except KeyError as e:
    logging.error(f"Error: {e} not found in config.ini. Please check your config file.")
    exit()

# Check if the API key and secret are placeholders
if api_key == "YOUR_API_KEY" or api_secret == "YOUR_API_SECRET":
    logging.error("Please update config.ini with your API_KEY and API_SECRET.")
    exit()

# Create a KiteConnect instance
kite = KiteConnect(api_key=api_key)

# Get the login URL
print("Please open the following URL in your browser to log in:")
print(kite.login_url())

# Get the request token from the user
request_token = input("Enter the request_token from the redirect URL: ")

# Generate the access token
try:
    data = kite.generate_session(request_token, api_secret=api_secret)
    access_token = data["access_token"]
    logging.info(f"Successfully generated access token: {access_token}")

    # Update the config.ini file with the access token
    config['KITE']['ACCESS_TOKEN'] = access_token
    with open(config_path, 'w') as configfile:
        config.write(configfile)
    logging.info(f"Access token has been saved to {config_path}")

except Exception as e:
    logging.error(f"Error generating access token: {e}")
