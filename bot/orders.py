"""
Order management logic for the trading bot.
"""
from .client import BinanceClient
from .logging_config import get_logger

class OrderManager:
    """Manages order creation and processing."""
    
    def __init__(self, client: BinanceClient):
        """
        Initializes the OrderManager.
        
        Args:
            client (BinanceClient): The Binance API client.
        """
        self.client = client
        self.logger = get_logger(__name__)

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, 
                    price: float = None, stop_price: float = None) -> dict:
        """
        Places an order and returns a clean summary.
        
        Args:
            symbol (str): The trading pair symbol.
            side (str): The order side ('BUY' or 'SELL').
            order_type (str): The order type ('MARKET', 'LIMIT', 'STOP_MARKET').
            quantity (float): The order quantity.
            price (float, optional): The limit price.
            stop_price (float, optional): The stop price.
            
        Returns:
            dict: A cleaned summary of the placed order.
        """
        self.logger.info(f"Placing {order_type} {side} order for {quantity} {symbol}")
        
        # Format quantity to 3 decimal places to avoid float precision issues as per rules
        qty_str = f"{quantity:.3f}"
        
        price_str = str(price) if price is not None else None
        stop_price_str = str(stop_price) if stop_price is not None else None

        response = self.client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=qty_str,
            price=price_str,
            stop_price=stop_price_str
        )
        
        self.logger.debug(f"Full order response: {response}")
        
        summary = {
            "orderId": response.get("orderId"),
            "symbol": response.get("symbol"),
            "side": response.get("side"),
            "type": response.get("type"),
            "origQty": response.get("origQty"),
            "executedQty": response.get("executedQty"),
            "avgPrice": response.get("avgPrice"),
            "status": response.get("status"),
            "price": response.get("price")
        }
        
        return summary
