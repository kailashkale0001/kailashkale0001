# Zerodha Trading Bot

This is a simple automated trading bot that connects to the Zerodha Kite Connect API to trade stocks on the Indian stock market. It uses a Simple Moving Average (SMA) crossover strategy to generate buy and sell signals.

## Features

*   Connects to Zerodha's Kite Connect API.
*   Trades on the NSE (National Stock Exchange) or BSE (Bombay Stock Exchange).
*   Implements a configurable SMA crossover trading strategy.
*   Receives real-time market data using WebSockets.
*   Logs all activities, including ticks received, signals generated, and orders placed.

## Prerequisites

*   A Zerodha account with API access enabled.
*   Python 3.6 or higher installed on your system.
*   `pip` for installing Python packages.

## Setup and Installation

1.  **Get the code:**
    *   Clone this repository or download the source code files.

2.  **Install System Dependencies:**
    *   This project uses libraries that have some system-level dependencies. On a Debian/Ubuntu system, you can install them with the following command:
        ```bash
        sudo apt-get update && sudo apt-get install -y libffi-dev python-dev-is-python3 python3-dev
        ```

3.  **Install Python Libraries:**
    *   Install the required Python packages using `pip` and the `requirements.txt` file:
        ```bash
        pip install -r requirements.txt
        ```

## Configuration

1.  **Get API Credentials:**
    *   Log in to the [Kite Developer Console](https://developers.kite.trade/) with your Zerodha account.
    *   Create a new app to get your `api_key` and `api_secret`.
    *   When creating the app, you will be asked for a `redirect_url`. You can use any valid URL (e.g., `https://www.google.com`). This URL will be used during the authentication process.

2.  **Configure the Bot:**
    *   Open the `config.ini` file in a text editor.
    *   Fill in your `API_KEY` and `API_SECRET` that you obtained from the Kite Developer Console.
    *   You can also configure the trading parameters:
        *   `INSTRUMENT`: The trading symbol of the stock you want to trade (e.g., `INFY`, `RELIANCE`).
        *   `QUANTITY`: The number of shares to trade in each order.
        *   `SHORT_PERIOD`: The period for the short-term SMA.
        *   `LONG_PERIOD`: The period for the long-term SMA.
        *   `EXCHANGE`: The exchange to trade on (e.g., `NSE`, `BSE`). Defaults to `NSE`.

## Running the Bot

There are two main steps to run the bot:

### 1. Generate an Access Token

The Kite Connect API requires an `access_token` for all authenticated requests. This token expires daily, so you will need to generate a new one each day you want to run the bot.

*   Run the `generate_access_token.py` script from your terminal:
    ```bash
    python generate_access_token.py
    ```
*   The script will print a login URL. Copy this URL and paste it into your web browser.
*   Log in with your Zerodha credentials.
*   After logging in, you will be redirected to the `redirect_url` you configured in your Kite app. The URL in your browser's address bar will contain a `request_token`.
*   Copy the `request_token` from the URL. It will be the value of the `request_token` query parameter.
*   Paste the `request_token` back into the terminal where the script is running and press Enter.
*   The script will then generate an `access_token` and save it to your `config.ini` file.

### 2. Start the Trading Bot

Once you have a valid `access_token` in your `config.ini` file, you can start the trading bot.

*   Run the `trading_bot.py` script:
    ```bash
    python trading_bot.py
    ```
*   The bot will start, connect to the WebSocket, and begin listening for market data. It will automatically place orders when the trading conditions of the SMA crossover strategy are met.
*   You can stop the bot by pressing `Ctrl+C` in the terminal.

## Disclaimer

This trading bot is provided for educational purposes only. Automated trading involves significant risks, including the risk of losing your entire investment. The author is not responsible for any financial losses you may incur by using this bot. Always test trading strategies in a simulated environment before deploying them with real money.
