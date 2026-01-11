"""
Kalshi Market Matcher

This module provides utilities to match player props with Kalshi markets.
It searches for markets that match a given player, prop type, and threshold.
"""

from sqlalchemy.orm import Session
from models import KalshiMarket, Player
from typing import Optional, List, Dict
import logging

logger = logging.getLogger(__name__)


class KalshiMatcher:
    """Match player props with Kalshi markets"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def find_matching_market(
        self,
        player_id: int,
        prop_type: str,
        threshold: float,
        threshold_tolerance: float = 0.5
    ) -> Optional[KalshiMarket]:
        """
        Find a Kalshi market that matches the given player, prop type, and threshold.
        
        Args:
            player_id: Internal player ID
            prop_type: Type of prop ("threes_made", "points", "rebounds", "assists")
            threshold: Threshold value (e.g., 2.5 for "2+ threes")
            threshold_tolerance: Allowed difference in threshold (default: 0.5)
        
        Returns:
            KalshiMarket if found, None otherwise
        """
        # Get player name
        player = self.db.query(Player).filter(Player.id == player_id).first()
        if not player:
            return None
        
        player_name = player.name
        
        # Search for markets matching player name and prop type
        # We'll do a fuzzy match on player name and exact match on prop type
        markets = self.db.query(KalshiMarket).filter(
            KalshiMarket.prop_type == prop_type,
            KalshiMarket.status == 'open'  # Only consider open markets
        ).all()
        
        # Filter by player name (case-insensitive, partial match)
        matching_markets = []
        for market in markets:
            if market.player_name and player_name.lower() in market.player_name.lower():
                # Check if threshold is close enough
                if market.threshold is not None:
                    threshold_diff = abs(market.threshold - threshold)
                    if threshold_diff <= threshold_tolerance:
                        matching_markets.append(market)
        
        # If multiple matches, prefer the one with closest threshold
        if matching_markets:
            # Sort by threshold difference
            matching_markets.sort(
                key=lambda m: abs(m.threshold - threshold) if m.threshold else float('inf')
            )
            return matching_markets[0]
        
        return None
    
    def find_matching_markets_for_combo(
        self,
        props: List[Dict]
    ) -> List[Optional[KalshiMarket]]:
        """
        Find matching Kalshi markets for a list of props.
        
        Args:
            props: List of dicts with keys: player_id, prop_type, threshold
        
        Returns:
            List of KalshiMarket objects (or None if no match found)
        """
        matches = []
        
        for prop in props:
            market = self.find_matching_market(
                player_id=prop["player_id"],
                prop_type=prop["prop_type"],
                threshold=prop["threshold"]
            )
            matches.append(market)
        
        return matches
    
    def get_market_prices(self, market: Optional[KalshiMarket]) -> Dict:
        """
        Extract price information from a Kalshi market.
        
        Args:
            market: KalshiMarket object or None
        
        Returns:
            Dict with yes_price and no_price (or None if market not found)
        """
        if market is None:
            return {
                "yes_price": None,
                "no_price": None,
                "market_ticker": None,
                "title": None
            }
        
        return {
            "yes_price": market.yes_price,
            "no_price": market.no_price,
            "market_ticker": market.market_ticker,
            "title": market.title
        }
