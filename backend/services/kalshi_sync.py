from sqlalchemy.orm import Session
from models import KalshiMarket
from kalshi_client import KalshiClient
from datetime import datetime
from typing import Dict
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class KalshiSyncService:
    """Service for syncing Kalshi market data"""
    
    def __init__(self, db: Session):
        self.db = db
        try:
            self.kalshi_client = KalshiClient()
        except Exception as e:
            logger.error(f"Failed to initialize Kalshi client: {e}")
            self.kalshi_client = None
    
    def sync_nba_markets(self):
        """Sync NBA prop markets from Kalshi"""
        if not self.kalshi_client:
            logger.warning("Kalshi client not available, skipping sync")
            return
        
        logger.info("Starting Kalshi NBA markets sync...")
        
        try:
            # Search for NBA-related markets
            markets = self.kalshi_client.search_markets("NBA")
            synced_count = 0
            
            for market in markets:
                ticker = market.get('ticker')
                if not ticker:
                    continue
                
                # Parse market details
                player_name = self._extract_player_name(market)
                prop_type = self._extract_prop_type(market)
                threshold = self._extract_threshold(market)
                
                # Check if market exists
                existing_market = self.db.query(KalshiMarket).filter(
                    KalshiMarket.market_ticker == ticker
                ).first()
                
                if existing_market:
                    # Update existing
                    existing_market.yes_price = market.get('yes_bid', 0)
                    existing_market.no_price = market.get('no_bid', 0)
                    existing_market.volume = market.get('volume', 0)
                    existing_market.open_interest = market.get('open_interest', 0)
                    existing_market.status = market.get('status', 'unknown')
                    existing_market.fetched_at = datetime.utcnow()
                else:
                    # Create new
                    new_market = KalshiMarket(
                        market_ticker=ticker,
                        title=market.get('title', ''),
                        player_name=player_name,
                        prop_type=prop_type,
                        threshold=threshold,
                        yes_price=market.get('yes_bid', 0),
                        no_price=market.get('no_bid', 0),
                        volume=market.get('volume', 0),
                        open_interest=market.get('open_interest', 0),
                        status=market.get('status', 'unknown'),
                        close_time=market.get('close_time'),
                    )
                    self.db.add(new_market)
                    synced_count += 1
            
            self.db.commit()
            logger.info(f"Kalshi sync complete. New markets: {synced_count}, Total markets: {len(markets)}")
            
        except Exception as e:
            logger.error(f"Error during Kalshi sync: {e}")
            self.db.rollback()
    
    def _extract_player_name(self, market: Dict) -> str:
        """Extract player name from market title"""
        title = market.get('title', '')
        # This is very simplified - you'll need to adjust based on actual Kalshi format
        # Example: "Will LeBron James score 25+ points?"
        
        # Try to extract name between "Will" and a verb
        match = re.search(r'Will\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', title)
        if match:
            return match.group(1)
        
        return "Unknown"
    
    def _extract_prop_type(self, market: Dict) -> str:
        """Extract prop type from market title"""
        title = market.get('title', '').lower()
        
        if 'three' in title or '3' in title:
            return 'threes_made'
        elif 'point' in title:
            return 'points'
        elif 'rebound' in title:
            return 'rebounds'
        elif 'assist' in title:
            return 'assists'
        else:
            return 'unknown'
    
    def _extract_threshold(self, market: Dict) -> float:
        """Extract threshold value from market title"""
        title = market.get('title', '')
        # Look for numbers in the title
        numbers = re.findall(r'\d+\.?\d*', title)
        
        if numbers:
            return float(numbers[0])
        
        return 0.0
    
    def close(self):
        """Close Kalshi client"""
        if self.kalshi_client:
            self.kalshi_client.close()
