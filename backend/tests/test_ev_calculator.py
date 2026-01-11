"""
Tests for Expected Value Calculator

These tests verify that the EV calculator correctly:
- Calculates expected value from probabilities and prices
- Handles missing Kalshi prices
- Generates appropriate recommendations
"""

import pytest
from models.ev_calculator import EVCalculator


class TestEVCalculator:
    """Test suite for EVCalculator"""
    
    def test_calculate_ev_positive_ev(self):
        """
        Test EV calculation when we have positive expected value.
        
        Scenario:
        - Our probability: 75% (0.75)
        - Kalshi YES price: 60 cents
        - Cost: $0.60
        - Payout if win: $1.00 - $0.60 = $0.40
        - EV = (0.75 × $0.40) - (0.25 × $0.60) = $0.30 - $0.15 = $0.15
        """
        result = EVCalculator.calculate_ev(
            our_probability=0.75,
            yes_price=60.0
        )
        
        assert result["expected_value"] == pytest.approx(0.15, abs=0.01)
        assert result["kalshi_implied_probability"] == pytest.approx(0.60, abs=0.01)
        assert result["cost"] == pytest.approx(0.60, abs=0.01)
        assert result["kalshi_payout"] == pytest.approx(0.40, abs=0.01)
        assert result["edge"] == pytest.approx(0.15, abs=0.01)
    
    def test_calculate_ev_negative_ev(self):
        """
        Test EV calculation when we have negative expected value.
        
        Scenario:
        - Our probability: 50% (0.50)
        - Kalshi YES price: 70 cents
        - Cost: $0.70
        - Payout if win: $1.00 - $0.70 = $0.30
        - EV = (0.50 × $0.30) - (0.50 × $0.70) = $0.15 - $0.35 = -$0.20
        """
        result = EVCalculator.calculate_ev(
            our_probability=0.50,
            yes_price=70.0
        )
        
        assert result["expected_value"] == pytest.approx(-0.20, abs=0.01)
        assert result["kalshi_implied_probability"] == pytest.approx(0.70, abs=0.01)
    
    def test_calculate_ev_no_kalshi_price(self):
        """
        Test EV calculation when Kalshi price is not available.
        Should return None values.
        """
        result = EVCalculator.calculate_ev(
            our_probability=0.75,
            yes_price=None
        )
        
        assert result["expected_value"] is None
        assert result["kalshi_implied_probability"] is None
        assert result["kalshi_payout"] is None
        assert result["cost"] is None
        assert result["edge"] is None
    
    def test_calculate_ev_break_even(self):
        """
        Test EV calculation at break-even point.
        
        Scenario:
        - Our probability: 60% (0.60)
        - Kalshi YES price: 60 cents
        - EV = (0.60 × $0.40) - (0.40 × $0.60) = $0.24 - $0.24 = $0.00
        """
        result = EVCalculator.calculate_ev(
            our_probability=0.60,
            yes_price=60.0
        )
        
        assert result["expected_value"] == pytest.approx(0.00, abs=0.01)
    
    def test_calculate_combo_ev_with_prices(self):
        """
        Test combo EV calculation when prices are available.
        """
        combo_prob = 0.50
        kalshi_prices = [60.0, 70.0, 65.0]
        
        result = EVCalculator.calculate_combo_ev(combo_prob, kalshi_prices)
        
        # Should calculate based on average price
        assert result["expected_value"] is not None
        assert result["kalshi_implied_probability"] is not None
    
    def test_calculate_combo_ev_no_prices(self):
        """
        Test combo EV calculation when no prices are available.
        """
        combo_prob = 0.50
        kalshi_prices = [None, None, None]
        
        result = EVCalculator.calculate_combo_ev(combo_prob, kalshi_prices)
        
        assert result["expected_value"] is None
        assert result["kalshi_implied_probability"] is None
    
    def test_get_recommendation_bet(self):
        """
        Test recommendation generation for positive EV above threshold.
        """
        recommendation = EVCalculator.get_recommendation(
            expected_value=0.10,
            min_ev_threshold=0.05
        )
        
        assert recommendation == "BET"
    
    def test_get_recommendation_pass(self):
        """
        Test recommendation generation for negative EV.
        """
        recommendation = EVCalculator.get_recommendation(
            expected_value=-0.05,
            min_ev_threshold=0.05
        )
        
        assert recommendation == "PASS"
    
    def test_get_recommendation_analyze_further(self):
        """
        Test recommendation generation for low positive EV.
        """
        recommendation = EVCalculator.get_recommendation(
            expected_value=0.02,
            min_ev_threshold=0.05
        )
        
        assert recommendation == "ANALYZE_FURTHER"
    
    def test_get_recommendation_no_ev(self):
        """
        Test recommendation generation when EV is None.
        """
        recommendation = EVCalculator.get_recommendation(
            expected_value=None,
            min_ev_threshold=0.05
        )
        
        assert recommendation == "ANALYZE_FURTHER"
    
    def test_get_recommendation_at_threshold(self):
        """
        Test recommendation generation exactly at threshold.
        """
        recommendation = EVCalculator.get_recommendation(
            expected_value=0.05,
            min_ev_threshold=0.05
        )
        
        assert recommendation == "BET"
