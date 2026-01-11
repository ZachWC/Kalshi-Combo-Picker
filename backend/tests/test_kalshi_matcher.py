"""
Tests for Kalshi Market Matcher

These tests verify that the matcher correctly:
- Finds matching Kalshi markets for player props
- Handles missing markets gracefully
- Matches based on player name, prop type, and threshold
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, Player, KalshiMarket
from services.kalshi_matcher import KalshiMatcher
from datetime import datetime


# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture
def db_session():
    """Create a test database session"""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    yield session
    
    session.close()
    Base.metadata.drop_all(engine)


@pytest.fixture
def sample_player(db_session):
    """Create a sample player for testing"""
    player = Player(
        id=1,
        nba_id="2544",
        name="LeBron James",
        team="LAL",
        position="F"
    )
    db_session.add(player)
    db_session.commit()
    return player


@pytest.fixture
def sample_markets(db_session):
    """Create sample Kalshi markets for testing"""
    markets = [
        KalshiMarket(
            market_ticker="NBA-LEBRON-PTS-25",
            title="Will LeBron James score 25+ points?",
            player_name="LeBron James",
            prop_type="points",
            threshold=25.0,
            yes_price=60.0,
            no_price=40.0,
            status="open"
        ),
        KalshiMarket(
            market_ticker="NBA-LEBRON-3PM-2",
            title="Will LeBron James make 2+ threes?",
            player_name="LeBron James",
            prop_type="threes_made",
            threshold=2.0,
            yes_price=50.0,
            no_price=50.0,
            status="open"
        ),
        KalshiMarket(
            market_ticker="NBA-CURRY-PTS-30",
            title="Will Stephen Curry score 30+ points?",
            player_name="Stephen Curry",
            prop_type="points",
            threshold=30.0,
            yes_price=70.0,
            no_price=30.0,
            status="open"
        ),
        KalshiMarket(
            market_ticker="NBA-LEBRON-PTS-25-CLOSED",
            title="Will LeBron James score 25+ points?",
            player_name="LeBron James",
            prop_type="points",
            threshold=25.0,
            yes_price=60.0,
            no_price=40.0,
            status="closed"  # Closed market should be ignored
        ),
    ]
    
    for market in markets:
        db_session.add(market)
    db_session.commit()
    
    return markets


class TestKalshiMatcher:
    """Test suite for KalshiMatcher"""
    
    def test_find_matching_market_exact_match(self, db_session, sample_player, sample_markets):
        """Test finding a market with exact match"""
        matcher = KalshiMatcher(db_session)
        
        market = matcher.find_matching_market(
            player_id=1,
            prop_type="points",
            threshold=25.0
        )
        
        assert market is not None
        assert market.market_ticker == "NBA-LEBRON-PTS-25"
        assert market.player_name == "LeBron James"
        assert market.prop_type == "points"
        assert market.threshold == 25.0
    
    def test_find_matching_market_threshold_tolerance(self, db_session, sample_player, sample_markets):
        """Test finding a market with threshold within tolerance"""
        matcher = KalshiMatcher(db_session)
        
        # Threshold of 24.5 should match market with threshold 25.0 (within 0.5 tolerance)
        market = matcher.find_matching_market(
            player_id=1,
            prop_type="points",
            threshold=24.5,
            threshold_tolerance=0.5
        )
        
        assert market is not None
        assert market.threshold == 25.0
    
    def test_find_matching_market_no_match(self, db_session, sample_player, sample_markets):
        """Test when no matching market exists"""
        matcher = KalshiMatcher(db_session)
        
        # Try to find a market that doesn't exist
        market = matcher.find_matching_market(
            player_id=1,
            prop_type="rebounds",
            threshold=10.0
        )
        
        assert market is None
    
    def test_find_matching_market_ignores_closed(self, db_session, sample_player, sample_markets):
        """Test that closed markets are ignored"""
        matcher = KalshiMatcher(db_session)
        
        # Should find the open market, not the closed one
        market = matcher.find_matching_market(
            player_id=1,
            prop_type="points",
            threshold=25.0
        )
        
        assert market is not None
        assert market.status == "open"
        assert market.market_ticker == "NBA-LEBRON-PTS-25"
    
    def test_find_matching_markets_for_combo(self, db_session, sample_player, sample_markets):
        """Test finding markets for multiple props"""
        matcher = KalshiMatcher(db_session)
        
        props = [
            {"player_id": 1, "prop_type": "points", "threshold": 25.0},
            {"player_id": 1, "prop_type": "threes_made", "threshold": 2.0},
        ]
        
        markets = matcher.find_matching_markets_for_combo(props)
        
        assert len(markets) == 2
        assert markets[0] is not None
        assert markets[0].prop_type == "points"
        assert markets[1] is not None
        assert markets[1].prop_type == "threes_made"
    
    def test_get_market_prices_with_market(self, db_session, sample_player, sample_markets):
        """Test extracting prices from a market"""
        matcher = KalshiMatcher(db_session)
        
        market = db_session.query(KalshiMarket).filter(
            KalshiMarket.market_ticker == "NBA-LEBRON-PTS-25"
        ).first()
        
        prices = matcher.get_market_prices(market)
        
        assert prices["yes_price"] == 60.0
        assert prices["no_price"] == 40.0
        assert prices["market_ticker"] == "NBA-LEBRON-PTS-25"
        assert prices["title"] == "Will LeBron James score 25+ points?"
    
    def test_get_market_prices_no_market(self, db_session):
        """Test extracting prices when market is None"""
        matcher = KalshiMatcher(db_session)
        
        prices = matcher.get_market_prices(None)
        
        assert prices["yes_price"] is None
        assert prices["no_price"] is None
        assert prices["market_ticker"] is None
        assert prices["title"] is None
    
    def test_find_matching_market_case_insensitive(self, db_session, sample_player, sample_markets):
        """Test that player name matching is case-insensitive"""
        # Create a player with different case
        player2 = Player(
            id=2,
            nba_id="201939",
            name="stephen curry",  # lowercase
            team="GSW",
            position="G"
        )
        db_session.add(player2)
        db_session.commit()
        
        matcher = KalshiMatcher(db_session)
        
        # Should still find the market (market has "Stephen Curry")
        market = matcher.find_matching_market(
            player_id=2,
            prop_type="points",
            threshold=30.0
        )
        
        assert market is not None
        assert "Curry" in market.player_name
