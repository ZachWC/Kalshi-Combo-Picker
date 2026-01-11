import httpx
from datetime import datetime
from typing import List, Dict, Optional
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NBAStatsClient:
    """Client for NBA Stats API"""
    
    BASE_URL = "https://stats.nba.com/stats"
    
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Referer': 'https://stats.nba.com/',
        'Origin': 'https://stats.nba.com',
        'Accept-Language': 'en-US,en;q=0.9',
    }
    
    def __init__(self):
        self.client = httpx.Client(headers=self.HEADERS, timeout=30.0)
        self.rate_limit_delay = 0.6  # seconds between requests
    
    def _make_request(self, endpoint: str, params: dict) -> dict:
        """Make request with rate limiting and error handling"""
        time.sleep(self.rate_limit_delay)
        
        try:
            response = self.client.get(f"{self.BASE_URL}/{endpoint}", params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error making request to {endpoint}: {e}")
            raise
    
    def get_players(self, season: str = "2024-25") -> List[Dict]:
        """Get all active players for the season"""
        params = {
            'LeagueID': '00',
            'Season': season,
            'IsOnlyCurrentSeason': '1'
        }
        
        data = self._make_request('commonallplayers', params)
        headers = data['resultSets'][0]['headers']
        rows = data['resultSets'][0]['rowSet']
        
        return [dict(zip(headers, row)) for row in rows]
    
    def get_player_game_log(self, player_id: str, season: str = "2024-25", 
                           season_type: str = "Regular Season") -> List[Dict]:
        """Get game log for a specific player"""
        params = {
            'PlayerID': player_id,
            'Season': season,
            'SeasonType': season_type
        }
        
        data = self._make_request('playergamelog', params)
        headers = data['resultSets'][0]['headers']
        rows = data['resultSets'][0]['rowSet']
        
        return [dict(zip(headers, row)) for row in rows]
    
    def get_todays_games(self) -> List[Dict]:
        """Get today's scheduled games"""
        today = datetime.now().strftime('%Y-%m-%d')
        params = {
            'LeagueID': '00',
            'GameDate': today
        }
        
        try:
            data = self._make_request('scoreboardV2', params)
            return data.get('resultSets', [{}])[0].get('rowSet', [])
        except Exception as e:
            logger.error(f"Error fetching today's games: {e}")
            return []
    
    def close(self):
        """Close the HTTP client"""
        self.client.close()
