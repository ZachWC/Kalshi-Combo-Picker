from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from database import get_db, init_db
from models import Player, GameStat, KalshiMarket
from services.data_ingestion import DataIngestionService
from services.kalshi_sync import KalshiSyncService
from services.kalshi_matcher import KalshiMatcher
from models.probability_calculator import ProbabilityCalculator
from models.ev_calculator import EVCalculator
from pydantic import BaseModel
from typing import List as TypingList

app = FastAPI(title="NBA Picker API", version="1.0.0")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()

@app.get("/")
async def root():
    return {"message": "NBA Picker API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

# Player endpoints
@app.get("/players", response_model=List[dict])
async def get_players(
    team: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all players, optionally filtered by team"""
    query = db.query(Player)
    
    if team:
        query = query.filter(Player.team == team)
    
    players = query.limit(limit).all()
    
    return [
        {
            "id": p.id,
            "nba_id": p.nba_id,
            "name": p.name,
            "team": p.team,
            "position": p.position
        }
        for p in players
    ]

@app.get("/players/{player_id}/stats")
async def get_player_stats(
    player_id: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get recent game stats for a player"""
    player = db.query(Player).filter(Player.id == player_id).first()
    
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    stats = db.query(GameStat)\
        .filter(GameStat.player_id == player_id)\
        .order_by(GameStat.game_date.desc())\
        .limit(limit)\
        .all()
    
    return {
        "player": {
            "id": player.id,
            "name": player.name,
            "team": player.team,
            "position": player.position
        },
        "recent_stats": [
            {
                "game_date": stat.game_date.isoformat(),
                "opponent": stat.opponent,
                "is_home": stat.is_home,
                "minutes_played": stat.minutes_played,
                "points": stat.points,
                "threes_made": stat.threes_made,
                "threes_attempted": stat.threes_attempted,
                "rebounds": stat.rebounds,
                "assists": stat.assists,
                "steals": stat.steals,
                "blocks": stat.blocks,
                "turnovers": stat.turnovers
            }
            for stat in stats
        ]
    }

# Data sync endpoints
@app.post("/sync-players")
async def sync_players(
    season: str = "2024-25",
    db: Session = Depends(get_db)
):
    """Manually trigger player sync from NBA API"""
    service = None
    try:
        service = DataIngestionService(db)
        service.sync_players(season)
        
        # Count players
        total_players = db.query(Player).count()
        
        return {
            "message": "Players synced successfully",
            "total_players": total_players,
            "season": season
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if service:
            service.close()

@app.post("/sync-stats")
async def sync_stats(
    player_id: Optional[int] = None,
    games_limit: int = 20,
    season: str = "2024-25",
    db: Session = Depends(get_db)
):
    """Sync game stats for a specific player or all players"""
    service = None
    try:
        service = DataIngestionService(db)
        
        if player_id:
            player = db.query(Player).filter(Player.id == player_id).first()
            if not player:
                raise HTTPException(status_code=404, detail="Player not found")
            service.sync_player_stats(player.id, player.nba_id, games_limit, season)
            return {"message": f"Stats synced for player {player.name}"}
        else:
            service.sync_all_player_stats(games_limit, season)
            return {"message": "Stats sync initiated for all players"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if service:
            service.close()

@app.post("/sync-kalshi")
async def sync_kalshi(db: Session = Depends(get_db)):
    """
    Sync NBA prop markets from Kalshi API.
    
    This endpoint fetches current NBA markets from Kalshi and stores/updates
    them in the database. Requires KALSHI_EMAIL and KALSHI_PASSWORD env vars.
    """
    service = None
    try:
        service = KalshiSyncService(db)
        service.sync_nba_markets()
        
        # Count total markets
        total_markets = db.query(KalshiMarket).count()
        open_markets = db.query(KalshiMarket).filter(
            KalshiMarket.status == 'open'
        ).count()
        
        return {
            "message": "Kalshi markets synced successfully",
            "total_markets": total_markets,
            "open_markets": open_markets
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if service:
            service.close()

# Analysis endpoints
class PropRequest(BaseModel):
    player_id: int
    prop_type: str  # "threes_made", "points", "rebounds", "assists"
    threshold: float

class AnalyzeComboRequest(BaseModel):
    props: TypingList[PropRequest]
    games_limit: int = 10

@app.post("/analyze-combo")
async def analyze_combo(
    request: AnalyzeComboRequest,
    db: Session = Depends(get_db),
    min_ev_threshold: float = 0.05
):
    """
    Calculate probabilities and Expected Value for a combo of props.
    
    This endpoint:
    1. Calculates individual probabilities for each prop based on recent stats
    2. Calculates combo probability (assuming independence)
    3. Finds matching Kalshi markets for each prop
    4. Calculates Expected Value based on Kalshi prices
    5. Generates a recommendation (BET/PASS/ANALYZE_FURTHER)
    """
    try:
        calculator = ProbabilityCalculator(db)
        matcher = KalshiMatcher(db)
        
        # Convert Pydantic models to dicts
        props_list = [
            {
                "player_id": prop.player_id,
                "prop_type": prop.prop_type,
                "threshold": prop.threshold
            }
            for prop in request.props
        ]
        
        # Calculate probabilities
        result = calculator.calculate_combo_probability(
            props_list,
            games_limit=request.games_limit
        )
        
        # Find matching Kalshi markets for each prop
        kalshi_markets = matcher.find_matching_markets_for_combo(props_list)
        
        # Extract prices and market info for each prop
        individual_market_info = []
        kalshi_yes_prices = []
        
        for i, market in enumerate(kalshi_markets):
            market_info = matcher.get_market_prices(market)
            individual_market_info.append(market_info)
            kalshi_yes_prices.append(market_info["yes_price"])
            
            # Add market info to individual probability result
            if i < len(result["individual_probabilities"]):
                result["individual_probabilities"][i]["kalshi_market"] = market_info
        
        # Calculate Expected Value for the combo
        combo_prob = result["combo_probability"]
        ev_result = EVCalculator.calculate_combo_ev(combo_prob, kalshi_yes_prices)
        
        # Generate recommendation
        recommendation = EVCalculator.get_recommendation(
            ev_result["expected_value"],
            min_ev_threshold=min_ev_threshold
        )
        
        return {
            "individual_probabilities": result["individual_probabilities"],
            "combo_probability": result["combo_probability"],
            "kalshi_implied_probability": ev_result["kalshi_implied_probability"],
            "expected_value": ev_result["expected_value"],
            "recommendation": recommendation,
            "details": {
                "games_analyzed": request.games_limit,
                "kalshi_payout": ev_result["kalshi_payout"],
                "cost": ev_result["cost"],
                "edge": ev_result["edge"],
                "markets_found": sum(1 for m in kalshi_markets if m is not None),
                "total_props": len(props_list)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

