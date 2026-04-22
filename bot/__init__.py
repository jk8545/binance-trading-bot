"""
Custom exceptions for the Binance Futures Testnet Trading Bot.
"""

class BinanceAPIError(Exception):
    """Exception raised for errors returned by the Binance API."""
    def __init__(self, message, status_code=None, response_body=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.response_body = response_body

    def __str__(self):
        return f"BinanceAPIError(status_code={self.status_code}, message={self.message})"


class NetworkError(Exception):
    """Exception raised for network-related errors (e.g., connection issues, timeouts)."""
    pass


class ValidationError(Exception):
    """Exception raised for input validation failures."""
    pass
