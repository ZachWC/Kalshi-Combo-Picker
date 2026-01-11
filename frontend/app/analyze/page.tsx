'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import {
  getPlayers,
  analyzeCombo,
  syncKalshi,
  type Player,
  type PropRequest,
  type AnalyzeComboResponse,
} from '@/lib/api';

export default function AnalyzePage() {
  const router = useRouter();
  const [players, setPlayers] = useState<Player[]>([]);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Combo builder state
  const [props, setProps] = useState<PropRequest[]>([]);
  const [gamesLimit, setGamesLimit] = useState(10);
  const [searchTerms, setSearchTerms] = useState<{ [key: number]: string }>({});
  
  // Analysis results
  const [results, setResults] = useState<AnalyzeComboResponse | null>(null);

  useEffect(() => {
    loadPlayers();
  }, []);

  const loadPlayers = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getPlayers();
      setPlayers(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load players');
    } finally {
      setLoading(false);
    }
  };

  const handleSyncKalshi = async () => {
    try {
      setSyncing(true);
      setError(null);
      const response = await syncKalshi();
      alert(`Kalshi markets synced! Total: ${response.total_markets}, Open: ${response.open_markets}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to sync Kalshi markets');
    } finally {
      setSyncing(false);
    }
  };

  const addProp = () => {
    if (players.length === 0) return;
    
    setProps([
      ...props,
      {
        player_id: players[0].id,
        prop_type: 'points',
        threshold: 20,
      },
    ]);
  };

  const removeProp = (index: number) => {
    setProps(props.filter((_, i) => i !== index));
    setResults(null); // Clear results when props change
  };

  const updateProp = (index: number, updates: Partial<PropRequest>) => {
    const newProps = [...props];
    newProps[index] = { ...newProps[index], ...updates };
    setProps(newProps);
    setResults(null); // Clear results when props change
  };

  const handleAnalyze = async () => {
    if (props.length === 0) {
      setError('Please add at least one prop to analyze');
      return;
    }

    try {
      setAnalyzing(true);
      setError(null);
      const response = await analyzeCombo(props, gamesLimit);
      setResults(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to analyze combo');
    } finally {
      setAnalyzing(false);
    }
  };

  const getFilteredPlayers = (searchTerm: string) => {
    return players.filter((player) =>
      player.name.toLowerCase().includes(searchTerm.toLowerCase())
    );
  };

  const getRecommendationColor = (rec: string) => {
    switch (rec) {
      case 'BET':
        return 'bg-green-100 text-green-800 border-green-300';
      case 'PASS':
        return 'bg-red-100 text-red-800 border-red-300';
      default:
        return 'bg-yellow-100 text-yellow-800 border-yellow-300';
    }
  };

  return (
    <div className="min-h-screen p-8 bg-gray-50">
      <div className="max-w-7xl mx-auto">
        <div className="mb-6 flex items-center justify-between">
          <h1 className="text-4xl font-bold">Combo Analyzer</h1>
          <button
            onClick={() => router.push('/')}
            className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
          >
            ← Back to Players
          </button>
        </div>

        {/* Sync Kalshi Button */}
        <div className="mb-6">
          <button
            onClick={handleSyncKalshi}
            disabled={syncing}
            className="px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700 disabled:opacity-50"
          >
            {syncing ? 'Syncing...' : 'Sync Kalshi Markets'}
          </button>
        </div>

        {error && (
          <div className="mb-4 p-4 bg-red-100 border border-red-400 text-red-700 rounded">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Left Column: Combo Builder */}
          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-2xl font-semibold mb-4">Build Your Combo</h2>

            {/* Games Limit */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Games to Analyze
              </label>
              <input
                type="number"
                min="5"
                max="30"
                value={gamesLimit}
                onChange={(e) => setGamesLimit(parseInt(e.target.value) || 10)}
                className="w-full px-3 py-2 border rounded"
              />
            </div>

            {/* Props List */}
            <div className="mb-4">
              {props.map((prop, index) => {
                const selectedPlayer = players.find((p) => p.id === prop.player_id);
                return (
                  <div
                    key={index}
                    className="mb-4 p-4 border rounded-lg bg-gray-50"
                  >
                    <div className="flex justify-between items-center mb-2">
                      <h3 className="font-semibold">Prop {index + 1}</h3>
                      <button
                        onClick={() => removeProp(index)}
                        className="text-red-600 hover:text-red-800"
                      >
                        Remove
                      </button>
                    </div>

                    {/* Player Selection */}
                    <div className="mb-2">
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Player
                      </label>
                      <input
                        type="text"
                        placeholder="Search players..."
                        value={searchTerms[index] || ''}
                        onChange={(e) =>
                          setSearchTerms({ ...searchTerms, [index]: e.target.value })
                        }
                        className="w-full px-3 py-2 border rounded mb-2"
                      />
                      <select
                        value={prop.player_id}
                        onChange={(e) =>
                          updateProp(index, { player_id: parseInt(e.target.value) })
                        }
                        className="w-full px-3 py-2 border rounded"
                      >
                        {getFilteredPlayers(searchTerms[index] || '').map((player) => (
                          <option key={player.id} value={player.id}>
                            {player.name} ({player.team || 'N/A'})
                          </option>
                        ))}
                      </select>
                    </div>

                    {/* Prop Type */}
                    <div className="mb-2">
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Prop Type
                      </label>
                      <select
                        value={prop.prop_type}
                        onChange={(e) =>
                          updateProp(index, {
                            prop_type: e.target.value as PropRequest['prop_type'],
                          })
                        }
                        className="w-full px-3 py-2 border rounded"
                      >
                        <option value="points">Points</option>
                        <option value="threes_made">3-Pointers Made</option>
                        <option value="rebounds">Rebounds</option>
                        <option value="assists">Assists</option>
                      </select>
                    </div>

                    {/* Threshold */}
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Threshold (e.g., 20 for "20+ points")
                      </label>
                      <input
                        type="number"
                        step="0.5"
                        value={prop.threshold}
                        onChange={(e) =>
                          updateProp(index, { threshold: parseFloat(e.target.value) || 0 })
                        }
                        className="w-full px-3 py-2 border rounded"
                      />
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Add Prop Button */}
            <button
              onClick={addProp}
              className="w-full px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 mb-4"
            >
              + Add Prop
            </button>

            {/* Analyze Button */}
            <button
              onClick={handleAnalyze}
              disabled={analyzing || props.length === 0}
              className="w-full px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {analyzing ? 'Analyzing...' : 'Analyze Combo'}
            </button>
          </div>

          {/* Right Column: Results */}
          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-2xl font-semibold mb-4">Analysis Results</h2>

            {!results ? (
              <div className="text-center py-12 text-gray-500">
                Build a combo and click "Analyze Combo" to see results
              </div>
            ) : (
              <div className="space-y-6">
                {/* Recommendation */}
                <div
                  className={`p-4 rounded-lg border-2 ${getRecommendationColor(
                    results.recommendation
                  )}`}
                >
                  <div className="flex items-center justify-between">
                    <h3 className="text-xl font-bold">Recommendation</h3>
                    <span className="text-2xl font-bold">{results.recommendation}</span>
                  </div>
                </div>

                {/* Expected Value */}
                {results.expected_value !== null && (
                  <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
                    <h3 className="font-semibold mb-2">Expected Value</h3>
                    <div className="text-3xl font-bold text-blue-700">
                      ${results.expected_value.toFixed(4)}
                    </div>
                    {results.details.edge !== null && (
                      <div className="text-sm text-gray-600 mt-1">
                        Edge: ${results.details.edge.toFixed(4)}
                      </div>
                    )}
                  </div>
                )}

                {/* Combo Probability */}
                <div className="p-4 bg-gray-50 rounded-lg">
                  <h3 className="font-semibold mb-2">Combo Probability</h3>
                  <div className="text-2xl font-bold">
                    {(results.combo_probability * 100).toFixed(2)}%
                  </div>
                  <div className="text-sm text-gray-600 mt-1">
                    Based on {results.details.games_analyzed} recent games per player
                  </div>
                </div>

                {/* Kalshi Implied Probability */}
                {results.kalshi_implied_probability !== null && (
                  <div className="p-4 bg-purple-50 rounded-lg border border-purple-200">
                    <h3 className="font-semibold mb-2">Kalshi Implied Probability</h3>
                    <div className="text-2xl font-bold text-purple-700">
                      {(results.kalshi_implied_probability * 100).toFixed(2)}%
                    </div>
                    {results.details.cost !== null && (
                      <div className="text-sm text-gray-600 mt-1">
                        Cost: ${results.details.cost.toFixed(2)} | Payout: $
                        {results.details.kalshi_payout?.toFixed(2) || 'N/A'}
                      </div>
                    )}
                  </div>
                )}

                {/* Individual Probabilities */}
                <div>
                  <h3 className="font-semibold mb-3">Individual Probabilities</h3>
                  <div className="space-y-3">
                    {results.individual_probabilities.map((prob, idx) => (
                      <div
                        key={idx}
                        className="p-3 bg-gray-50 rounded border border-gray-200"
                      >
                        <div className="flex justify-between items-start mb-2">
                          <div>
                            <div className="font-semibold">{prob.player_name}</div>
                            <div className="text-sm text-gray-600">
                              {prob.prop_type.replace('_', ' ')} ≥ {prob.threshold}
                            </div>
                          </div>
                          <div className="text-right">
                            <div className="text-lg font-bold">
                              {(prob.probability * 100).toFixed(1)}%
                            </div>
                          </div>
                        </div>
                        {prob.kalshi_market && prob.kalshi_market.yes_price !== null && (
                          <div className="mt-2 pt-2 border-t border-gray-300 text-xs text-gray-600">
                            <div>
                              Kalshi Price: {prob.kalshi_market.yes_price}¢
                            </div>
                            {prob.kalshi_market.market_ticker && (
                              <div className="text-xs text-gray-500">
                                {prob.kalshi_market.market_ticker}
                              </div>
                            )}
                          </div>
                        )}
                        {prob.kalshi_market && prob.kalshi_market.yes_price === null && (
                          <div className="mt-2 pt-2 border-t border-gray-300 text-xs text-yellow-600">
                            No matching Kalshi market found
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>

                {/* Summary Stats */}
                <div className="p-4 bg-gray-50 rounded-lg text-sm">
                  <div className="grid grid-cols-2 gap-2">
                    <div>
                      <span className="text-gray-600">Markets Found:</span>{' '}
                      <span className="font-semibold">
                        {results.details.markets_found} / {results.details.total_props}
                      </span>
                    </div>
                    <div>
                      <span className="text-gray-600">Games Analyzed:</span>{' '}
                      <span className="font-semibold">{results.details.games_analyzed}</span>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
