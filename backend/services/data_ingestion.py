from sqlalchemy.orm import Session
from models import Player, GameStat
from nba_client import NBAStatsClient
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataIngestionService:
    """Service for ingesting NBA data into database"""
    
    def __init__(self, db: Session):
        self.db = db
        self.nba_client = NBAStatsClient()
    
    def sync_players(self, season: str = "2024-25"):
        """Sync all active players to database"""
        logger.info(f"Starting player sync for season {season}...")
        
        try:
            players_data = self.nba_client.get_players(season)
            synced_count = 0
            
            for player_data in players_data:
                nba_id = str(player_data['PERSON_ID'])
                
                # Check if player exists
                existing_player = self.db.query(Player).filter(
                    Player.nba_id == nba_id
                ).first()
                
                if existing_player:
                    # Update existing player
                    existing_player.name = player_data['DISPLAY_FIRST_LAST']
                    existing_player.team = player_data.get('TEAM_ABBREVIATION')
                    existing_player.updated_at = datetime.utcnow()
                else:
                    # Create new player
                    player = Player(
                        nba_id=nba_id,
                        name=player_data['DISPLAY_FIRST_LAST'],
                        team=player_data.get('TEAM_ABBREVIATION'),
                    )
                    self.db.add(player)
                    synced_count += 1
            
            self.db.commit()
            logger.info(f"Player sync complete. New players: {synced_count}, Total in response: {len(players_data)}")
            
        except Exception as e:
            logger.error(f"Error during player sync: {e}")
            self.db.rollback()
            raise
    
    def sync_player_stats(self, player_id: int, nba_player_id: str, 
                         games_limit: int = 20, season: str = "2024-25"):
        """Sync recent game stats for a player"""
        logger.info(f"Syncing stats for player ID {nba_player_id}...")
        
        try:
            game_logs = self.nba_client.get_player_game_log(nba_player_id, season)
            synced_count = 0
            
            for game in game_logs[:games_limit]:
                # Parse game date
                try:
                    game_date = datetime.strptime(game['GAME_DATE'], '%b %d, %Y')
                except:
                    game_date = datetime.strptime(game['GAME_DATE'], '%Y-%m-%d')
                
                # Check if stat already exists
                existing_stat = self.db.query(GameStat).filter(
                    GameStat.player_id == player_id,
                    GameStat.game_date == game_date
                ).first()
                
                if existing_stat:
                    continue
                
                # Parse matchup to get opponent and home/away
                matchup = game.get('MATCHUP', '')
                is_home = 'vs.' in matchup
                opponent = matchup.split('vs.' if is_home else '@')[-1].strip() if matchup else 'UNK'
                
                # Create new game stat
                stat = GameStat(
                    player_id=player_id,
                    game_date=game_date,
                    opponent=opponent,
                    is_home=is_home,
                    minutes_played=float(game.get('MIN', 0) or 0),
                    points=int(game.get('PTS', 0) or 0),
                    threes_made=int(game.get('FG3M', 0) or 0),
                    threes_attempted=int(game.get('FG3A', 0) or 0),
                    rebounds=int(game.get('REB', 0) or 0),
                    assists=int(game.get('AST', 0) or 0),
                    steals=int(game.get('STL', 0) or 0),
                    blocks=int(game.get('BLK', 0) or 0),
                    turnovers=int(game.get('TOV', 0) or 0),
                )
                self.db.add(stat)
                synced_count += 1
            
            self.db.commit()
            logger.info(f"Synced {synced_count} new game stats for player {nba_player_id}")
            
        except Exception as e:
            logger.error(f"Error syncing stats for player {nba_player_id}: {e}")
            self.db.rollback()
    
    def sync_all_player_stats(self, games_limit: int = 20, season: str = "2024-25"):
        """Sync stats for all players in database"""
        logger.info("Starting full stats sync for all players...")
        
        players = self.db.query(Player).all()
        total = len(players)
        
        for idx, player in enumerate(players, 1):
            logger.info(f"Syncing player {idx}/{total}: {player.name}")
            try:
                self.sync_player_stats(player.id, player.nba_id, games_limit, season)
            except Exception as e:
                logger.error(f"Failed to sync player {player.name}: {e}")
                continue
        
        logger.info("Full stats sync complete")
    
    def close(self):
        """Close NBA client"""
        self.nba_client.close()
