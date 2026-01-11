'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { getPlayerStats, type PlayerStats } from '@/lib/api';

export default function PlayerPage() {
  const params = useParams();
  const router = useRouter();
  const playerId = parseInt(params.id as string);
  
  const [stats, setStats] = useState<PlayerStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (playerId) {
      loadStats();
    }
  }, [playerId]);

  const loadStats = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getPlayerStats(playerId, 20);
      setStats(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load player stats');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen p-8">
        <div className="max-w-6xl mx-auto">
          <div className="text-center py-12">Loading player stats...</div>
        </div>
      </div>
    );
  }

  if (error || !stats) {
    return (
      <div className="min-h-screen p-8">
        <div className="max-w-6xl mx-auto">
          <div className="text-center py-12">
            <p className="text-red-600 mb-4">{error || 'Player not found'}</p>
            <button
              onClick={() => router.push('/')}
              className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              Back to Players
            </button>
          </div>
        </div>
      </div>
    );
  }

  const { player, recent_stats } = stats;

  return (
    <div className="min-h-screen p-8">
      <div className="max-w-6xl mx-auto">
        <button
          onClick={() => router.push('/')}
          className="mb-6 px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
        >
          ← Back to Players
        </button>

        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2">{player.name}</h1>
          <div className="text-gray-600">
            <p>Team: {player.team || 'N/A'}</p>
            <p>Position: {player.position || 'N/A'}</p>
          </div>
        </div>

        <div className="mb-6">
          <h2 className="text-2xl font-semibold mb-4">Recent Game Stats</h2>
          
          {recent_stats.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              No stats available. Stats may need to be synced.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full bg-white border border-gray-300">
                <thead className="bg-gray-100">
                  <tr>
                    <th className="px-4 py-2 border-b text-left">Date</th>
                    <th className="px-4 py-2 border-b text-left">Opponent</th>
                    <th className="px-4 py-2 border-b text-left">Home/Away</th>
                    <th className="px-4 py-2 border-b text-right">MIN</th>
                    <th className="px-4 py-2 border-b text-right">PTS</th>
                    <th className="px-4 py-2 border-b text-right">3PM</th>
                    <th className="px-4 py-2 border-b text-right">REB</th>
                    <th className="px-4 py-2 border-b text-right">AST</th>
                    <th className="px-4 py-2 border-b text-right">STL</th>
                    <th className="px-4 py-2 border-b text-right">BLK</th>
                  </tr>
                </thead>
                <tbody>
                  {recent_stats.map((stat, idx) => (
                    <tr key={idx} className="hover:bg-gray-50">
                      <td className="px-4 py-2 border-b">
                        {new Date(stat.game_date).toLocaleDateString()}
                      </td>
                      <td className="px-4 py-2 border-b">{stat.opponent}</td>
                      <td className="px-4 py-2 border-b">
                        {stat.is_home ? 'Home' : 'Away'}
                      </td>
                      <td className="px-4 py-2 border-b text-right">
                        {stat.minutes_played.toFixed(1)}
                      </td>
                      <td className="px-4 py-2 border-b text-right font-semibold">
                        {stat.points}
                      </td>
                      <td className="px-4 py-2 border-b text-right">
                        {stat.threes_made}
                      </td>
                      <td className="px-4 py-2 border-b text-right">
                        {stat.rebounds}
                      </td>
                      <td className="px-4 py-2 border-b text-right">
                        {stat.assists}
                      </td>
                      <td className="px-4 py-2 border-b text-right">
                        {stat.steals}
                      </td>
                      <td className="px-4 py-2 border-b text-right">
                        {stat.blocks}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {recent_stats.length > 0 && (
          <div className="mt-8 p-4 bg-gray-50 rounded">
            <h3 className="font-semibold mb-2">Averages (Last {recent_stats.length} games)</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <div>
                <span className="text-gray-600">Points:</span>{' '}
                <span className="font-semibold">
                  {(recent_stats.reduce((sum, s) => sum + s.points, 0) / recent_stats.length).toFixed(1)}
                </span>
              </div>
              <div>
                <span className="text-gray-600">3PM:</span>{' '}
                <span className="font-semibold">
                  {(recent_stats.reduce((sum, s) => sum + s.threes_made, 0) / recent_stats.length).toFixed(1)}
                </span>
              </div>
              <div>
                <span className="text-gray-600">Rebounds:</span>{' '}
                <span className="font-semibold">
                  {(recent_stats.reduce((sum, s) => sum + s.rebounds, 0) / recent_stats.length).toFixed(1)}
                </span>
              </div>
              <div>
                <span className="text-gray-600">Assists:</span>{' '}
                <span className="font-semibold">
                  {(recent_stats.reduce((sum, s) => sum + s.assists, 0) / recent_stats.length).toFixed(1)}
                </span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

