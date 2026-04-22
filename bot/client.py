"""
Binance REST API client wrapper for the Futures Testnet.
"""
import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode

from . import BinanceAPIError, NetworkError
from .logging_config import get_logger

class BinanceClient:
    """Client for interacting with the Binance Futures Testnet API."""
    
    def __init__(self, api_key: str, api_secret: str):
        """
        Initializes the BinanceClient.
        
        Args:
            api_key (str): The Binance API key.
            api_secret (str): The Binance API secret.
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = "https://testnet.binancefuture.com"
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key
        })
        self.logger = get_logger(__name__)

    def _sign(self, params: dict) -> str:
        """
        Generates HMAC SHA256 signature for API request parameters.
        
        Args:
            params (dict): The request parameters.
            
        Returns:
            str: The hexadecimal signature.
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature

    def _request(self, method: str, endpoint: str, params: dict = None) -> dict:
        """
        Makes a signed HTTP request to the Binance API.
        
        Args:
            method (str): The HTTP method (e.g., 'GET', 'POST').
            endpoint (str): The API endpoint path.
            params (dict, optional): The request parameters. Defaults to None.
            
        Returns:
            dict: The parsed JSON response.
            
        Raises:
            BinanceAPIError: If the API returns an error response.
            NetworkError: If a connection error or timeout occurs.
        """
        if params is None:
            params = {}
            
        # Add timestamp
        params['timestamp'] = int(time.time() * 1000)
        
        # Add signature
        params['signature'] = self._sign(params)
        
        url = f"{self.base_url}{endpoint}"
        
        self.logger.debug(f"Making {method} request to {url} with params: {params}")
        
        try:
            response = self.session.request(method, url, params=params, timeout=10)
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Network error during request: {str(e)}")
            raise NetworkError(f"Network error: {str(e)}") from e

        try:
            json_response = response.json()
        except ValueError:
            json_response = response.text

        self.logger.debug(f"Received response ({response.status_code}): {json_response}")

        if not response.ok:
            error_msg = "Unknown API Error"
            if isinstance(json_response, dict) and 'msg' in json_response:
                error_msg = json_response['msg']
            raise BinanceAPIError(
                message=error_msg,
                status_code=response.status_code,
                response_body=json_response
            )

        return json_response

    def place_order(self, symbol: str, side: str, order_type: str, quantity: str, 
                    price: str = None, stop_price: str = None, time_in_force: str = "GTC") -> dict:
        """
        Places an order on the exchange.
        
        Args:
            symbol (str): The trading pair symbol.
            side (str): The order side ('BUY' or 'SELL').
            order_type (str): The order type ('MARKET', 'LIMIT', 'STOP_MARKET').
            quantity (str): The order quantity as a string.
            price (str, optional): The limit price. Required for LIMIT orders.
            stop_price (str, optional): The stop price. Required for STOP_MARKET orders.
            time_in_force (str, optional): Time in force. Defaults to 'GTC'.
            
        Returns:
            dict: The API response representing the placed order.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity
        }
        
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force
        elif order_type == "STOP_MARKET":
            params["stopPrice"] = stop_price
            
        return self._request("POST", "/fapi/v1/order", params=params)

    def get_exchange_info(self) -> dict:
        """
        Retrieves exchange trading rules and symbol information.
        Does not require authentication.
        
        Returns:
            dict: The exchange information.
            
        Raises:
            NetworkError: If a connection error occurs.
            BinanceAPIError: If the API returns an error.
        """
        url = f"{self.base_url}/fapi/v1/exchangeInfo"
        self.logger.debug(f"Making GET request to {url}")
        
        try:
            response = requests.get(url, timeout=10)
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Network error during exchange info request: {str(e)}")
            raise NetworkError(f"Network error fetching exchange info: {str(e)}") from e
            
        try:
            json_response = response.json()
        except ValueError:
            json_response = response.text
            
        self.logger.debug(f"Received exchange info response ({response.status_code})")
        
        if not response.ok:
            error_msg = "Unknown API Error"
            if isinstance(json_response, dict) and 'msg' in json_response:
                error_msg = json_response['msg']
            raise BinanceAPIError(
                message=error_msg,
                status_code=response.status_code,
                response_body=json_response
            )
            
        return json_response
