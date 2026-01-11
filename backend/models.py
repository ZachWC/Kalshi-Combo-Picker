from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Player(Base):
    __tablename__ = "players"
    
    id = Column(Integer, primary_key=True, index=True)
    nba_id = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=False)
    team = Column(String)
    position = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    game_stats = relationship("GameStat", back_populates="player", cascade="all, delete-orphan")

class GameStat(Base):
    __tablename__ = "game_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False, index=True)
    game_date = Column(DateTime, nullable=False, index=True)
    opponent = Column(String)
    is_home = Column(Boolean, default=False)
    minutes_played = Column(Float, default=0.0)
    points = Column(Integer, default=0)
    threes_made = Column(Integer, default=0)
    threes_attempted = Column(Integer, default=0)
    rebounds = Column(Integer, default=0)
    assists = Column(Integer, default=0)
    steals = Column(Integer, default=0)
    blocks = Column(Integer, default=0)
    turnovers = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    player = relationship("Player", back_populates="game_stats")

class KalshiMarket(Base):
    __tablename__ = "kalshi_markets"
    
    id = Column(Integer, primary_key=True, index=True)
    market_ticker = Column(String, unique=True, nullable=False, index=True)
    title = Column(String)
    player_name = Column(String, index=True)
    prop_type = Column(String)  # "threes_made", "points", "rebounds", "assists"
    threshold = Column(Float)
    yes_price = Column(Float)  # Price in cents (0-100)
    no_price = Column(Float)
    volume = Column(Integer, default=0)
    open_interest = Column(Integer, default=0)
    status = Column(String)  # "open", "closed"
    close_time = Column(DateTime)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    
class Analysis(Base):
    __tablename__ = "analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    combo_props = Column(JSON)  # Store the prop combination
    calculated_probability = Column(Float)
    kalshi_implied_probability = Column(Float, nullable=True)
    expected_value = Column(Float, nullable=True)
    recommendation = Column(String)
    individual_probabilities = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
