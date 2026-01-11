const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface Player {
  id: number;
  nba_id: string;
  name: string;
  team: string | null;
  position: string | null;
}

export interface GameStat {
  game_date: string;
  opponent: string;
  is_home: boolean;
  minutes_played: number;
  points: number;
  threes_made: number;
  threes_attempted: number;
  rebounds: number;
  assists: number;
  steals: number;
  blocks: number;
  turnovers: number;
}

export interface PlayerStats {
  player: Player;
  recent_stats: GameStat[];
}

export async function getPlayers(team?: string, limit: number = 100): Promise<Player[]> {
  const params = new URLSearchParams();
  if (team) params.append('team', team);
  params.append('limit', limit.toString());
  
  const response = await fetch(`${API_URL}/players?${params}`);
  if (!response.ok) {
    throw new Error('Failed to fetch players');
  }
  return response.json();
}

export async function getPlayerStats(playerId: number, limit: number = 10): Promise<PlayerStats> {
  const response = await fetch(`${API_URL}/players/${playerId}/stats?limit=${limit}`);
  if (!response.ok) {
    throw new Error('Failed to fetch player stats');
  }
  return response.json();
}

export async function syncPlayers(season: string = '2024-25'): Promise<any> {
  const response = await fetch(`${API_URL}/sync-players?season=${season}`, {
    method: 'POST',
  });
  if (!response.ok) {
    throw new Error('Failed to sync players');
  }
  return response.json();
}

export interface PropRequest {
  player_id: number;
  prop_type: 'threes_made' | 'points' | 'rebounds' | 'assists';
  threshold: number;
}

export interface IndividualProbability {
  player_id: number;
  player_name: string;
  prop_type: string;
  threshold: number;
  probability: number;
  kalshi_market?: {
    yes_price: number | null;
    no_price: number | null;
    market_ticker: string | null;
    title: string | null;
  };
}

export interface AnalyzeComboResponse {
  individual_probabilities: IndividualProbability[];
  combo_probability: number;
  kalshi_implied_probability: number | null;
  expected_value: number | null;
  recommendation: 'BET' | 'PASS' | 'ANALYZE_FURTHER';
  details: {
    games_analyzed: number;
    kalshi_payout: number | null;
    cost: number | null;
    edge: number | null;
    markets_found: number;
    total_props: number;
  };
}

export async function analyzeCombo(
  props: PropRequest[],
  gamesLimit: number = 10
): Promise<AnalyzeComboResponse> {
  const response = await fetch(`${API_URL}/analyze-combo`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      props,
      games_limit: gamesLimit,
    }),
  });
  if (!response.ok) {
    throw new Error('Failed to analyze combo');
  }
  return response.json();
}

export async function syncKalshi(): Promise<any> {
  const response = await fetch(`${API_URL}/sync-kalshi`, {
    method: 'POST',
  });
  if (!response.ok) {
    throw new Error('Failed to sync Kalshi markets');
  }
  return response.json();
}

