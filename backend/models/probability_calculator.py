from sqlalchemy.orm import Session
from models import Player, GameStat
from typing import List, Dict, Optional
import math

class ProbabilityCalculator:
    """Calculate probabilities for player props using weighted recent games"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def calculate_prop_probability(
        self,
        player_id: int,
        prop_type: str,
        threshold: float,
        games_limit: int = 10
    ) -> float:
        """
        Calculate probability that a player will hit a prop threshold.
        
        Args:
            player_id: Internal player ID
            prop_type: "threes_made", "points", "rebounds", "assists"
            threshold: Threshold value (e.g., 2.5 for "2+ threes")
            games_limit: Number of recent games to consider
        
        Returns:
            Probability between 0 and 1
        """
        # Get recent game stats
        stats = self.db.query(GameStat)\
            .filter(GameStat.player_id == player_id)\
            .order_by(GameStat.game_date.desc())\
            .limit(games_limit)\
            .all()
        
        if not stats:
            return 0.0
        
        # Calculate weighted probability with exponential decay
        total_weight = 0.0
        weighted_hits = 0.0
        
        for idx, stat in enumerate(stats):
            # Exponential decay: most recent game has weight 1.0, older games have less weight
            weight = math.exp(-0.05 * idx)  # Decay factor
            
            # Check if prop hit
            prop_value = self._get_prop_value(stat, prop_type)
            hit = 1 if prop_value >= threshold else 0
            
            total_weight += weight
            weighted_hits += weight * hit
        
        if total_weight == 0:
            return 0.0
        
        return weighted_hits / total_weight
    
    def _get_prop_value(self, stat: GameStat, prop_type: str) -> float:
        """Extract the prop value from a game stat"""
        prop_map = {
            "threes_made": stat.threes_made,
            "points": stat.points,
            "rebounds": stat.rebounds,
            "assists": stat.assists,
            "steals": stat.steals,
            "blocks": stat.blocks,
        }
        
        return float(prop_map.get(prop_type, 0))
    
    def calculate_combo_probability(
        self,
        props: List[Dict],
        games_limit: int = 10
    ) -> Dict:
        """
        Calculate probability for a combo of props (assumes independence).
        
        Args:
            props: List of dicts with keys: player_id, prop_type, threshold
            games_limit: Number of recent games to consider per player
        
        Returns:
            Dict with individual probabilities and combo probability
        """
        individual_probs = []
        
        for prop in props:
            player_id = prop["player_id"]
            prop_type = prop["prop_type"]
            threshold = prop["threshold"]
            
            # Get player name
            player = self.db.query(Player).filter(Player.id == player_id).first()
            player_name = player.name if player else f"Player {player_id}"
            
            # Calculate individual probability
            prob = self.calculate_prop_probability(
                player_id, prop_type, threshold, games_limit
            )
            
            individual_probs.append({
                "player_id": player_id,
                "player_name": player_name,
                "prop_type": prop_type,
                "threshold": threshold,
                "probability": round(prob, 4)
            })
        
        # Calculate combo probability (assumes independence)
        combo_prob = 1.0
        for prob_data in individual_probs:
            combo_prob *= prob_data["probability"]
        
        return {
            "individual_probabilities": individual_probs,
            "combo_probability": round(combo_prob, 4)
        }

