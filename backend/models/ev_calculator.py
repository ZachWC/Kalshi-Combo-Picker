"""
Expected Value (EV) Calculator

This module calculates the expected value of a bet based on:
- Our calculated probability of the event occurring
- Kalshi's market prices (yes_price and no_price)

Expected Value Formula:
EV = (Probability of Win × Net Payout) - (Probability of Loss × Cost)

Where:
- Cost = yes_price (in cents, converted to dollars)
- Net Payout = $1.00 - Cost (if you win, you get $1 back, minus what you paid)
- Probability of Win = our calculated probability
- Probability of Loss = 1 - our calculated probability
"""

from typing import Optional, Dict, List


class EVCalculator:
    """Calculate Expected Value for Kalshi markets"""
    
    @staticmethod
    def calculate_ev(
        our_probability: float,
        yes_price: Optional[float],
        no_price: Optional[float] = None
    ) -> Dict:
        """
        Calculate Expected Value for a bet.
        
        Args:
            our_probability: Our calculated probability (0-1)
            yes_price: Kalshi's YES price in cents (0-100)
            no_price: Kalshi's NO price in cents (0-100), optional
        
        Returns:
            Dict with:
                - expected_value: EV in dollars
                - kalshi_implied_probability: Probability implied by Kalshi odds
                - kalshi_payout: Payout if we win (in dollars)
                - cost: Cost of the bet (in dollars)
                - edge: Our advantage (in dollars)
        """
        # If no Kalshi price available, return None values
        if yes_price is None:
            return {
                "expected_value": None,
                "kalshi_implied_probability": None,
                "kalshi_payout": None,
                "cost": None,
                "edge": None
            }
        
        # Convert price from cents to dollars
        # yes_price is what you pay to buy a YES contract
        cost = yes_price / 100.0
        
        # If you win, you get $1.00 back (minus what you paid)
        payout_if_win = 1.00 - cost
        
        # Kalshi's implied probability is the inverse of the price
        # If yes_price is 60 cents, implied probability is 60%
        kalshi_implied_prob = yes_price / 100.0
        
        # Calculate Expected Value
        # EV = (P(win) × payout) - (P(loss) × cost)
        prob_win = our_probability
        prob_loss = 1.0 - our_probability
        
        expected_value = (prob_win * payout_if_win) - (prob_loss * cost)
        
        # Calculate edge (our advantage)
        edge = expected_value
        
        return {
            "expected_value": round(expected_value, 4),
            "kalshi_implied_probability": round(kalshi_implied_prob, 4),
            "kalshi_payout": round(payout_if_win, 4),
            "cost": round(cost, 4),
            "edge": round(edge, 4)
        }
    
    @staticmethod
    def calculate_combo_ev(
        combo_probability: float,
        kalshi_yes_prices: List[Optional[float]]
    ) -> Dict:
        """
        Calculate Expected Value for a combo bet.
        
        For combo bets, we need to find the combined market or calculate
        based on individual market prices.
        
        Args:
            combo_probability: Our calculated combo probability (0-1)
            kalshi_yes_prices: List of YES prices for each prop in the combo
        
        Returns:
            Dict with EV information
        """
        # If we have prices for all props, we can estimate combo market price
        # In practice, Kalshi may have a specific combo market
        # For now, we'll use the product of individual prices as an estimate
        
        if not kalshi_yes_prices or all(p is None for p in kalshi_yes_prices):
            return {
                "expected_value": None,
                "kalshi_implied_probability": None,
                "kalshi_payout": None,
                "cost": None,
                "edge": None
            }
        
        # Estimate combo price as product of individual prices (if independent)
        # This is a simplification - actual combo markets may have different pricing
        valid_prices = [p for p in kalshi_yes_prices if p is not None]
        if not valid_prices:
            return {
                "expected_value": None,
                "kalshi_implied_probability": None,
                "kalshi_payout": None,
                "cost": None,
                "edge": None
            }
        
        # Use average price as a proxy (in practice, you'd look for actual combo market)
        avg_price = sum(valid_prices) / len(valid_prices)
        
        # For combo, we'll use the average price as an estimate
        # Note: This is simplified - real combo markets have their own pricing
        return EVCalculator.calculate_ev(combo_probability, avg_price)
    
    @staticmethod
    def get_recommendation(expected_value: Optional[float], min_ev_threshold: float = 0.05) -> str:
        """
        Generate a recommendation based on Expected Value.
        
        Args:
            expected_value: Calculated EV in dollars
            min_ev_threshold: Minimum EV threshold to recommend BET (default: $0.05)
        
        Returns:
            "BET" if EV > threshold, "PASS" if EV <= 0, "ANALYZE_FURTHER" otherwise
        """
        if expected_value is None:
            return "ANALYZE_FURTHER"
        
        if expected_value >= min_ev_threshold:
            return "BET"
        elif expected_value <= 0:
            return "PASS"
        else:
            return "ANALYZE_FURTHER"
