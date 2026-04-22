"""
Input validation functions for the trading bot.
"""
from . import ValidationError

def validate_symbol(symbol: str, valid_symbols: list[str]) -> str:
    """
    Validates a trading symbol against a list of valid symbols.
    
    Args:
        symbol (str): The symbol to validate.
        valid_symbols (list[str]): The list of valid symbols from the exchange.
        
    Returns:
        str: The uppercase, validated symbol.
        
    Raises:
        ValidationError: If the symbol is not in the valid symbols list.
    """
    symbol_upper = symbol.upper()
    if symbol_upper not in valid_symbols:
        raise ValidationError(f"Symbol '{symbol_upper}' is not a valid trading pair.")
    return symbol_upper

def validate_side(side: str) -> str:
    """
    Validates the order side.
    
    Args:
        side (str): The order side ('BUY' or 'SELL').
        
    Returns:
        str: The uppercase, validated side.
        
    Raises:
        ValidationError: If the side is not 'BUY' or 'SELL'.
    """
    side_upper = side.upper()
    if side_upper not in ["BUY", "SELL"]:
        raise ValidationError(f"Side must be 'BUY' or 'SELL', got '{side_upper}'.")
    return side_upper

def validate_order_type(order_type: str) -> str:
    """
    Validates the order type.
    
    Args:
        order_type (str): The order type.
        
    Returns:
        str: The uppercase, validated order type.
        
    Raises:
        ValidationError: If the order type is not one of the supported types.
    """
    type_upper = order_type.upper()
    if type_upper not in ["MARKET", "LIMIT", "STOP_MARKET"]:
        raise ValidationError(f"Order type must be 'MARKET', 'LIMIT', or 'STOP_MARKET', got '{type_upper}'.")
    return type_upper

def validate_quantity(quantity) -> float:
    """
    Validates the order quantity.
    
    Args:
        quantity: The quantity to validate.
        
    Returns:
        float: The validated quantity as a float.
        
    Raises:
        ValidationError: If the quantity is non-numeric or <= 0.
    """
    try:
        qty_float = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Quantity must be numeric, got '{quantity}'.")
        
    if qty_float <= 0:
        raise ValidationError(f"Quantity must be greater than 0, got {qty_float}.")
        
    return qty_float

def validate_price(price, order_type: str) -> float | None:
    """
    Validates the order price based on the order type.
    
    Args:
        price: The price to validate.
        order_type (str): The type of the order.
        
    Returns:
        float | None: The validated price as a float, or None if not applicable.
        
    Raises:
        ValidationError: If the price is invalid for the given order type.
    """
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        try:
            price_float = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Price must be numeric, got '{price}'.")
        if price_float <= 0:
            raise ValidationError(f"Price must be greater than 0 for LIMIT orders, got {price_float}.")
        return price_float
    elif order_type == "MARKET":
        if price is not None:
            raise ValidationError("Price must be None (or omitted) for MARKET orders.")
        return None
    
    # For STOP_MARKET, price is ignored according to Binance docs (stopPrice is used instead)
    return None

def validate_stop_price(stop_price, order_type: str) -> float | None:
    """
    Validates the stop price based on the order type.
    
    Args:
        stop_price: The stop price to validate.
        order_type (str): The type of the order.
        
    Returns:
        float | None: The validated stop price as a float, or None if not applicable.
        
    Raises:
        ValidationError: If the stop price is invalid for the given order type.
    """
    if order_type == "STOP_MARKET":
        if stop_price is None:
            raise ValidationError("Stop price is required for STOP_MARKET orders.")
        try:
            sp_float = float(stop_price)
        except (ValueError, TypeError):
            raise ValidationError(f"Stop price must be numeric, got '{stop_price}'.")
        if sp_float <= 0:
            raise ValidationError(f"Stop price must be greater than 0 for STOP_MARKET orders, got {sp_float}.")
        return sp_float
        
    # For non-stop orders, stop_price is ignored
    return None
