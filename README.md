# Binance Futures Testnet Trading Bot

## Overview
This is a production-quality Python trading bot for placing orders on the Binance Futures Testnet. It provides a robust Command Line Interface (CLI) with full input validation, explicit error handling, and comprehensive logging. The bot currently supports Market, Limit, and Stop Market orders.

## Prerequisites
- Python 3.10+
- A Binance Futures Testnet account. You can create one at [https://testnet.binancefuture.com](https://testnet.binancefuture.com).
- API Keys generated from your Binance Futures Testnet account (under API Management).

## Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/trading_bot.git
   cd trading_bot
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration
The bot requires your Binance Testnet API key and secret. You can provide these either via CLI flags or environment variables.

It is recommended to set `BINANCE_API_KEY` and `BINANCE_API_SECRET` as environment variables using a `.env` file in the root directory.

Create a `.env` file:
```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

## Usage Examples
Run `cli.py` to place orders. The bot will summarize your request and ask for confirmation before placing the order.

**1. Market BUY**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**2. Market SELL**
```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.05
```

**3. Limit BUY**
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 60000.50
```

**4. Limit SELL**
```bash
python cli.py --symbol SOLUSDT --side SELL --type LIMIT --quantity 2.5 --price 150.00
```

**5. Stop Market Order**
```bash
python cli.py --symbol BNBUSDT --side SELL --type STOP_MARKET --quantity 1.0 --stop-price 500.00
```

## Project Structure
```text
trading_bot/
├── bot/
│   ├── __init__.py          # Defines custom exceptions: BinanceAPIError, NetworkError, ValidationError
│   ├── client.py            # The core Binance REST API client wrapper
│   ├── orders.py            # Order placement logic and OrderManager class
│   ├── validators.py        # Input validation rules and functions
│   └── logging_config.py    # Logging setup and initialization
├── logs/
│   ├── sample_market_order.log # Example log of a successful Market order
│   └── sample_limit_order.log  # Example log of a successful Limit order
├── cli.py                   # The Command Line Interface entry point
├── README.md                # This documentation file
└── requirements.txt         # Project dependencies
```

## Logging
The bot maintains detailed logs of its operations.
- **Log File Location:** `logs/trading_bot.log`
- **Console Output:** `INFO` level logs (high-level actions like placing orders).
- **File Output:** `DEBUG` level logs (detailed request parameters, HMAC signatures, HTTP statuses, and full API JSON responses).

## Error Handling
The bot uses custom exceptions to strictly manage different error states.

| Error Type | Trigger | Resulting Behavior |
| :--- | :--- | :--- |
| `ValidationError` | Invalid CLI arguments (e.g., negative price, invalid symbol). | Halts execution, prints clear error message, and exits (code 1) before making any API requests. |
| `BinanceAPIError` | 4xx or 5xx response from the Binance API. | Prints the HTTP status code and exact error message from the exchange, then exits (code 1). |
| `NetworkError` | Connection timeouts, DNS issues, or dropped connections. | Prints a network failure message and exits (code 1). Retries can be added manually. |
| `Exception` (Unexpected) | Any unhandled Python exception. | Logs the full traceback to the debug log file, prints a generic error message to console, and exits (code 1). |

## Assumptions
1. **Time in Force:** All LIMIT orders assume `timeInForce="GTC"` (Good 'Til Canceled) by default.
2. **Quantity Precision:** Order quantity is safely cast and transmitted as a string with 3 decimal places to prevent float precision issues (e.g., `0.001` format). Price assumes string casting is sufficient or specific format as needed.
3. **Environment:** The bot solely operates on the Binance Futures Testnet (`https://testnet.binancefuture.com`), ensuring user funds are not at risk during execution.
