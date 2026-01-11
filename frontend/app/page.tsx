'use client';

import { useState, useEffect } from 'react';
import { getPlayers, syncPlayers, type Player } from '@/lib/api';
import Link from 'next/link';

export default function Home() {
  const [players, setPlayers] = useState<Player[]>([]);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [teamFilter, setTeamFilter] = useState('');

  useEffect(() => {
    loadPlayers();
  }, []);

  const loadPlayers = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getPlayers(teamFilter || undefined);
      setPlayers(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load players');
    } finally {
      setLoading(false);
    }
  };

  const handleSyncPlayers = async () => {
    try {
      setSyncing(true);
      setError(null);
      await syncPlayers();
      await loadPlayers();
      alert('Players synced successfully!');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to sync players');
    } finally {
      setSyncing(false);
    }
  };

  const filteredPlayers = players.filter(player =>
    player.name.toLowerCase().includes(searchTerm.toLowerCase()) &&
    (teamFilter === '' || player.team === teamFilter)
  );

  const uniqueTeams = Array.from(new Set(players.map(p => p.team).filter(Boolean))).sort();

  return (
    <div className="min-h-screen p-8">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-4xl font-bold mb-8">NBA Picker - Player Database</h1>
        
        <div className="mb-6 flex gap-4 items-center">
          <button
            onClick={handleSyncPlayers}
            disabled={syncing}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
          >
            {syncing ? 'Syncing...' : 'Sync Players from NBA API'}
          </button>
          
          <Link
            href="/analyze"
            className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
          >
            Analyze Combo
          </Link>
          
          <select
            value={teamFilter}
            onChange={(e) => setTeamFilter(e.target.value)}
            className="px-4 py-2 border rounded"
          >
            <option value="">All Teams</option>
            {uniqueTeams.map(team => (
              <option key={team} value={team}>{team}</option>
            ))}
          </select>
          
          <input
            type="text"
            placeholder="Search players..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="px-4 py-2 border rounded flex-1"
          />
        </div>

        {error && (
          <div className="mb-4 p-4 bg-red-100 border border-red-400 text-red-700 rounded">
            {error}
          </div>
        )}

        {loading ? (
          <div className="text-center py-12">Loading players...</div>
        ) : (
          <>
            <div className="mb-4 text-gray-600">
              Showing {filteredPlayers.length} of {players.length} players
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {filteredPlayers.map((player) => (
                <Link
                  key={player.id}
                  href={`/players/${player.id}`}
                  className="block p-4 border rounded-lg hover:shadow-lg transition-shadow"
                >
                  <h2 className="text-xl font-semibold mb-2">{player.name}</h2>
                  <div className="text-sm text-gray-600">
                    <p>Team: {player.team || 'N/A'}</p>
                    <p>Position: {player.position || 'N/A'}</p>
                  </div>
                </Link>
              ))}
            </div>

            {filteredPlayers.length === 0 && !loading && (
              <div className="text-center py-12 text-gray-500">
                No players found. Try syncing players first.
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

