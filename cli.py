"""
Command Line Interface for the Binance Futures Testnet Trading Bot.
"""
import os
import sys
import argparse
from dotenv import load_dotenv

from bot import BinanceAPIError, NetworkError, ValidationError
from bot.client import BinanceClient
from bot.validators import (
    validate_symbol, validate_side, validate_order_type,
    validate_quantity, validate_price, validate_stop_price
)
from bot.orders import OrderManager
from bot.logging_config import get_logger

def print_box(title, data: dict):
    """Prints a formatted box with key-value data."""
    width = 40
    print(f"┌{'─' * (width - 2)}┐")
    print(f"│ {title.center(width - 4)} │")
    print(f"├{'─' * (width - 2)}┤")
    for k, v in data.items():
        if v is not None:
            line = f"{k}: {v}"
            print(f"│ {line.ljust(width - 4)} │")
    print(f"└{'─' * (width - 2)}┘")


def main():
    """Main CLI entry point."""
    load_dotenv()
    logger = get_logger("cli")

    parser = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot")
    parser.add_argument("--symbol", type=str, required=True, help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", type=str, required=True, choices=["BUY", "SELL"], help="Order side")
    parser.add_argument("--type", type=str, required=True, choices=["MARKET", "LIMIT", "STOP_MARKET"], help="Order type")
    parser.add_argument("--quantity", type=float, required=True, help="Order quantity")
    parser.add_argument("--price", type=float, help="Limit price (required for LIMIT orders)")
    parser.add_argument("--stop-price", type=float, help="Stop price (required for STOP_MARKET orders)")
    parser.add_argument("--api-key", type=str, help="Binance API Key")
    parser.add_argument("--api-secret", type=str, help="Binance API Secret")

    args = parser.parse_args()

    # Flow 1: Load API credentials
    api_key = args.api_key or os.getenv("BINANCE_API_KEY")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        print("❌ Error: API key and secret are required.")
        sys.exit(1)

    try:
        # Flow 2: Instantiate client
        client = BinanceClient(api_key=api_key, api_secret=api_secret)

        # Flow 3: Fetch valid symbols
        exchange_info = client.get_exchange_info()
        valid_symbols = [s["symbol"] for s in exchange_info.get("symbols", [])]

        # Flow 4: Validate inputs
        symbol = validate_symbol(args.symbol, valid_symbols)
        side = validate_side(args.side)
        order_type = validate_order_type(args.type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)

    except ValidationError as e:
        print(f"❌ Validation Error: {str(e)}")
        sys.exit(1)
    except BinanceAPIError as e:
        print(f"❌ API Error ({e.status_code}): {e.message}")
        sys.exit(1)
    except NetworkError as e:
        print(f"❌ Network Error: {str(e)}")
        sys.exit(1)
    except Exception as e:
        logger.exception("Unexpected error during setup/validation.")
        print("❌ Unexpected error occurred. Check logs for details.")
        sys.exit(1)

    # Flow 5: Print ORDER REQUEST SUMMARY
    request_data = {
        "Symbol": symbol,
        "Side": side,
        "Type": order_type,
        "Quantity": f"{quantity:.3f}"
    }
    if price is not None:
        request_data["Price"] = price
    if stop_price is not None:
        request_data["Stop Price"] = stop_price

    print_box("ORDER REQUEST SUMMARY", request_data)

    # Flow 6: Prompt to proceed
    try:
        proceed = input("Proceed? [y/N]: ").strip().lower()
        if proceed not in ["y", "yes"]:
            print("Cancelled.")
            sys.exit(0)
    except KeyboardInterrupt:
        print("\nCancelled.")
        sys.exit(0)

    # Flow 7 & 8: Place order and print result
    try:
        manager = OrderManager(client)
        summary = manager.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price
        )

        print("✅ Order placed successfully!")
        
        response_data = {
            "Order ID": summary.get("orderId"),
            "Status": summary.get("status"),
            "Executed Qty": summary.get("executedQty"),
            "Avg Price": summary.get("avgPrice")
        }
        print_box("ORDER RESPONSE", response_data)

    except BinanceAPIError as e:
        print(f"❌ API Error ({e.status_code}): {e.message}")
        sys.exit(1)
    except NetworkError as e:
        print(f"❌ Network Error: {str(e)}")
        sys.exit(1)
    except Exception as e:
        logger.exception("Unexpected error during order placement.")
        print("❌ Unexpected error occurred. Check logs for details.")
        sys.exit(1)

if __name__ == "__main__":
    main()
