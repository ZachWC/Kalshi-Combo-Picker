import httpx
from typing import List, Dict, Optional
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class KalshiClient:
    """Client for Kalshi API"""
    
    BASE_URL = "https://api.elections.kalshi.com/trade-api/v2"
    
    def __init__(self):
        self.email = os.getenv("KALSHI_EMAIL")
        self.password = os.getenv("KALSHI_PASSWORD")
        self.token = None
        self.client = httpx.Client(timeout=30.0)
        
        if self.email and self.password:
            self._login()
    
    def _login(self):
        """Authenticate with Kalshi"""
        try:
            response = self.client.post(
                f"{self.BASE_URL}/login",
                json={"email": self.email, "password": self.password}
            )
            response.raise_for_status()
            self.token = response.json()['token']
            self.client.headers.update({"Authorization": f"Bearer {self.token}"})
            logger.info("Successfully authenticated with Kalshi")
        except Exception as e:
            logger.error(f"Failed to authenticate with Kalshi: {e}")
            raise
    
    def get_markets(self, limit: int = 100, cursor: Optional[str] = None) -> Dict:
        """Get available markets"""
        params = {'limit': limit}
        if cursor:
            params['cursor'] = cursor
        
        try:
            response = self.client.get(f"{self.BASE_URL}/markets", params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching markets: {e}")
            return {'markets': [], 'cursor': None}
    
    def search_markets(self, query: str) -> List[Dict]:
        """Search for markets by query string"""
        # Note: Kalshi's API structure may vary - adjust based on their docs
        all_markets = []
        cursor = None
        
        # Fetch multiple pages if needed
        for _ in range(5):  # Limit to 5 pages
            result = self.get_markets(limit=100, cursor=cursor)
            markets = result.get('markets', [])
            
            # Filter markets by query
            filtered = [m for m in markets if query.lower() in m.get('title', '').lower()]
            all_markets.extend(filtered)
            
            cursor = result.get('cursor')
            if not cursor:
                break
        
        return all_markets
    
    def get_market_by_ticker(self, ticker: str) -> Optional[Dict]:
        """Get specific market by ticker"""
        try:
            response = self.client.get(f"{self.BASE_URL}/markets/{ticker}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching market {ticker}: {e}")
            return None
    
    def get_orderbook(self, ticker: str) -> Optional[Dict]:
        """Get orderbook for a market"""
        try:
            response = self.client.get(f"{self.BASE_URL}/markets/{ticker}/orderbook")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching orderbook for {ticker}: {e}")
            return None
    
    def close(self):
        """Close the HTTP client"""
        self.client.close()
