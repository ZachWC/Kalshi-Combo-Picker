# Kalshi NBA Combo Picker - Project Plan

## Project Overview

An AI-powered application that analyzes NBA player prop bets on Kalshi to identify positive expected value (+EV) opportunities. The system calculates true probabilities based on recent player performance and compares them against Kalshi's market odds to find profitable parlay combinations.

**Primary Goal:** Learn AI engineering skills while building a practical tool for NBA betting analysis.

**Secondary Goal:** Gain experience with production-grade development practices (Docker, databases, APIs, ML models).

---

## Problem Statement

When betting on NBA player prop parlays on Kalshi, users currently must:
1. Manually research each player's recent statistics
2. Calculate probability of each prop hitting based on recent performance
3. Combine individual probabilities to get parlay probability
4. Compare calculated odds vs Kalshi's offered odds
5. Identify if the bet has positive expected value

**This is time-consuming and error-prone.**

## Solution

Automate the entire process:
- Fetch real-time NBA player statistics from NBA Stats API
- Calculate probabilities using statistical models (starting simple, evolving to ML)
- Integrate with Kalshi API to get current market odds
- Identify parlays where our calculated probability suggests better odds than Kalshi offers
- Present recommendations in a clean web interface

---

## Technology Stack

### Backend
- **Language:** Python 3.11
- **Framework:** FastAPI (modern, fast, auto-documentation)
- **Database:** PostgreSQL 15 (relational, robust)
- **ORM:** SQLAlchemy (database abstraction, migrations)
- **ML/Stats:** pandas, numpy, scikit-learn
- **APIs:** httpx (async HTTP client)

### Frontend
- **Framework:** Next.js 14 (React framework, familiar to developer)
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **State Management:** React hooks
- **Charts:** Recharts (for visualizations)

### Infrastructure
- **Containerization:** Docker & Docker Compose
- **Database:** PostgreSQL in Docker
- **Deployment:** Railway (or similar PaaS)
- **Background Jobs:** Python schedule library

### Data Sources
- **NBA Stats:** stats.nba.com API (free, official)
- **Betting Markets:** Kalshi API (requires account)

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                        │
│                  (Next.js React Frontend)                    │
│  - Player selection                                          │
│  - Prop configuration (threes, points, rebounds, assists)   │
│  - Analysis results display                                  │
│  - EV calculations and recommendations                       │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST
┌────────────────────────▼────────────────────────────────────┐
│                    BACKEND API LAYER                         │
│                    (FastAPI Python)                          │
│  Routes:                                                     │
│  - GET /players (list all players)                          │
│  - GET /players/{id}/stats (recent stats)                   │
│  - POST /analyze-combo (calculate probabilities)            │
│  - GET /recommendations (find +EV opportunities)            │
│  - POST /sync-players (manual data refresh)                 │
└───────┬─────────────────────────────┬──────────────────────┘
        │                             │
        │                             │
┌───────▼──────────┐         ┌────────▼──────────────────────┐
│  PROBABILITY     │         │    DATA INGESTION LAYER       │
│  CALCULATOR      │         │                               │
│                  │         │  - NBA Stats Client           │
│ - Recent stats   │         │  - Kalshi API Client          │
│ - Weighted avg   │         │  - Data sync services         │
│ - ML models      │         │  - Background scheduler       │
│ - EV calculation │         │                               │
└──────────────────┘         └────────┬──────────────────────┘
                                      │
                             ┌────────▼────────┐
                             │   PostgreSQL    │
                             │    Database     │
                             │                 │
                             │ Tables:         │
                             │ - players       │
                             │ - game_stats    │
                             │ - kalshi_markets│
                             │ - analyses      │
                             └─────────────────┘
```

---

## Database Schema

### Table: `players`
Stores NBA player information.

| Column      | Type     | Constraints           | Description                    |
|-------------|----------|-----------------------|--------------------------------|
| id          | INTEGER  | PRIMARY KEY           | Internal unique identifier     |
| nba_id      | STRING   | UNIQUE, NOT NULL      | NBA's official player ID       |
| name        | STRING   | NOT NULL              | Player full name               |
| team        | STRING   |                       | Current team abbreviation      |
| position    | STRING   |                       | Position (G, F, C)             |
| created_at  | DATETIME | DEFAULT NOW()         | Record creation timestamp      |
| updated_at  | DATETIME | DEFAULT NOW()         | Last update timestamp          |

**Indexes:** nba_id, id

### Table: `game_stats`
Stores individual game statistics for each player.

| Column           | Type     | Constraints           | Description                    |
|------------------|----------|-----------------------|--------------------------------|
| id               | INTEGER  | PRIMARY KEY           | Unique identifier              |
| player_id        | INTEGER  | FOREIGN KEY, NOT NULL | References players.id          |
| game_date        | DATETIME | NOT NULL              | Date of the game               |
| opponent         | STRING   |                       | Opponent team abbreviation     |
| is_home          | BOOLEAN  | DEFAULT FALSE         | True if home game              |
| minutes_played   | FLOAT    | DEFAULT 0             | Minutes played                 |
| points           | INTEGER  | DEFAULT 0             | Points scored                  |
| threes_made      | INTEGER  | DEFAULT 0             | Three-pointers made            |
| threes_attempted | INTEGER  | DEFAULT 0             | Three-pointers attempted       |
| rebounds         | INTEGER  | DEFAULT 0             | Total rebounds                 |
| assists          | INTEGER  | DEFAULT 0             | Assists                        |
| steals           | INTEGER  | DEFAULT 0             | Steals                         |
| blocks           | INTEGER  | DEFAULT 0             | Blocks                         |
| turnovers        | INTEGER  | DEFAULT 0             | Turnovers                      |
| created_at       | DATETIME | DEFAULT NOW()         | Record creation timestamp      |

**Indexes:** player_id, game_date
**Relationship:** Many-to-one with players (one player has many game stats)

### Table: `kalshi_markets`
Stores current Kalshi market odds for NBA props.

| Column         | Type     | Constraints           | Description                         |
|----------------|----------|-----------------------|-------------------------------------|
| id             | INTEGER  | PRIMARY KEY           | Unique identifier                   |
| market_ticker  | STRING   | UNIQUE, NOT NULL      | Kalshi's market identifier          |
| title          | STRING   |                       | Market title/description            |
| player_name    | STRING   |                       | Player name extracted from title    |
| prop_type      | STRING   |                       | Type: threes_made, points, etc.     |
| threshold      | FLOAT    |                       | Threshold value (e.g., 2.5 threes)  |
| yes_price      | FLOAT    |                       | Price for YES in cents (0-100)      |
| no_price       | FLOAT    |                       | Price for NO in cents (0-100)       |
| volume         | INTEGER  | DEFAULT 0             | Trading volume                      |
| open_interest  | INTEGER  | DEFAULT 0             | Open interest                       |
| status         | STRING   |                       | Market status (open, closed)        |
| close_time     | DATETIME |                       | Market close time                   |
| fetched_at     | DATETIME | DEFAULT NOW()         | When data was fetched               |

**Indexes:** market_ticker, player_name

### Table: `analyses`
Stores analysis results for combo bets.

| Column                      | Type     | Constraints    | Description                              |
|-----------------------------|----------|----------------|------------------------------------------|
| id                          | INTEGER  | PRIMARY KEY    | Unique identifier                        |
| combo_props                 | JSON     |                | Array of props in combo                  |
| calculated_probability      | FLOAT    |                | Our calculated probability (0-1)         |
| kalshi_implied_probability  | FLOAT    |                | Probability implied by Kalshi odds       |
| expected_value              | FLOAT    |                | Expected value in cents                  |
| recommendation              | STRING   |                | BET / PASS / ANALYZE_FURTHER             |
| individual_probabilities    | JSON     |                | Breakdown per player/prop                |
| created_at                  | DATETIME | DEFAULT NOW()  | Analysis timestamp                       |

---

## Core Features & Functionality

### Phase 1: Foundation (Current Phase)
**Goal:** Get basic infrastructure working

- [x] Docker setup with PostgreSQL
- [x] Database models and schema
- [ ] NBA Stats API integration
- [ ] Data ingestion pipeline
- [ ] Basic probability calculator (simple weighted average)
- [ ] FastAPI endpoints for player data
- [ ] Simple frontend to view players and stats

**Success Criteria:** Can fetch NBA data and store in database, view in browser.

### Phase 2: Kalshi Integration
**Goal:** Connect to betting markets

- [ ] Kalshi API client
- [ ] Sync Kalshi market data
- [ ] Parse market titles to extract player/prop/threshold
- [ ] Store and update market odds
- [ ] Display current odds in UI

**Success Criteria:** Can see current Kalshi odds alongside player stats.

### Phase 3: Probability Calculation
**Goal:** Calculate accurate probabilities

- [ ] Simple probability calculator (weighted recent games)
- [ ] Handle different prop types (threes, points, rebounds, assists)
- [ ] Combo probability calculator (assumes independence initially)
- [ ] Expected Value (EV) calculator
- [ ] Recommendation engine (bet if EV > threshold)

**Success Criteria:** Can input a combo and get probability + EV output.

### Phase 4: Advanced Features
**Goal:** Improve accuracy and usability

- [ ] Correlation modeling (same-team players aren't independent)
- [ ] Home/away split analysis
- [ ] Opponent defense ratings
- [ ] ML model for probability (logistic regression, XGBoost)
- [ ] Feature engineering (recent trends, minutes played, etc.)
- [ ] Historical tracking (track predictions vs actual results)
- [ ] Backtesting system

**Success Criteria:** Better accuracy than simple averages, can track performance.

### Phase 5: Production & Polish
**Goal:** Make it production-ready

- [ ] Automated data syncing (every 4-6 hours)
- [ ] Alert system for high EV opportunities
- [ ] User authentication (if needed)
- [ ] Mobile responsive design
- [ ] Deployment to Railway/Vercel
- [ ] Monitoring and logging
- [ ] Error handling and retry logic

**Success Criteria:** Runs reliably without manual intervention.

---

## API Endpoints Design

### Player Endpoints

**GET /players**
```json
Response: [
  {
    "id": 1,
    "nba_id": "2544",
    "name": "LeBron James",
    "team": "LAL",
    "position": "F"
  },
  ...
]
```

**GET /players/{player_id}/stats?limit=10**
```json
Response: {
  "player": {
    "id": 1,
    "name": "LeBron James",
    "team": "LAL"
  },
  "recent_stats": [
    {
      "game_date": "2024-12-27",
      "opponent": "BOS",
      "points": 28,
      "threes_made": 3,
      "rebounds": 8,
      "assists": 7
    },
    ...
  ]
}
```

### Analysis Endpoints

**POST /analyze-combo**
```json
Request: {
  "props": [
    {
      "player_id": 1,
      "prop_type": "threes_made",
      "threshold": 2
    },
    {
      "player_id": 5,
      "prop_type": "points",
      "threshold": 20
    }
  ]
}

Response: {
  "individual_probabilities": [
    {
      "player_id": 1,
      "player_name": "LeBron James",
      "prop_type": "threes_made",
      "threshold": 2,
      "probability": 0.85
    },
    {
      "player_id": 5,
      "player_name": "Stephen Curry",
      "prop_type": "points",
      "threshold": 20,
      "probability": 0.92
    }
  ],
  "combo_probability": 0.782,  // 0.85 * 0.92
  "kalshi_implied_probability": 0.65,  // Based on Kalshi odds
  "expected_value": 0.132,  // EV in dollars
  "recommendation": "BET",  // BET, PASS, or ANALYZE_FURTHER
  "details": {
    "kalshi_payout": 1.54,  // If Kalshi offers 54 cents for yes
    "our_fair_price": 0.782,  // What price should be based on our calc
    "edge": 0.132  // Our advantage
  }
}
```

**GET /recommendations?min_ev=0.05**
```json
Response: [
  {
    "combo": [...],
    "expected_value": 0.132,
    "probability": 0.782,
    "kalshi_odds": {...}
  },
  ...
]
```

### Data Management Endpoints

**POST /sync-players**
```json
Response: {
  "message": "Synced 450 players",
  "new_players": 12,
  "updated_players": 438
}
```

**POST /sync-stats?days_back=30**
```json
Response: {
  "message": "Stats sync initiated",
  "players_processed": 450,
  "games_synced": 13500
}
```

---

## Probability Calculation Methodology

### Simple Weighted Average (Phase 1)

For a prop like "Player X makes 2+ threes":

1. Get last N games (default: 10)
2. For each game, check if player made 2+ threes
3. Apply exponential decay weighting (recent games weighted more)
4. Calculate weighted success rate

**Example:**
```python
Last 10 games (most recent first):
Game 1: 3 threes made → HIT (weight: 1.00)
Game 2: 1 three made  → MISS (weight: 0.95)
Game 3: 4 threes made → HIT (weight: 0.90)
Game 4: 2 threes made → HIT (weight: 0.86)
...

Weighted probability = (1.00 + 0.90 + 0.86 + ...) / (1.00 + 0.95 + 0.90 + 0.86 + ...)
                     = 0.75 (75% chance)
```

### Combo Probability (Phase 1 - Simple)

Assumes independence:
```
P(A and B and C) = P(A) × P(B) × P(C)

Example:
LeBron 2+ threes: 75%
Curry 25+ points: 85%
Durant 7+ rebounds: 60%

Combo probability = 0.75 × 0.85 × 0.60 = 0.3825 (38.25%)
```

### Expected Value Calculation

```
EV = (Probability of Win × Payout) - (Probability of Loss × Cost)

If Kalshi offers 60 cents for YES (you pay 60¢, win $1):
- Cost: $0.60
- Payout if win: $1.00
- Net win: $0.40

Our calculated probability: 75%

EV = (0.75 × $0.40) - (0.25 × $0.60)
   = $0.30 - $0.15
   = $0.15

Positive EV! This is a good bet.
```

### ML-Based Probability (Phase 4)

Features to consider:
- Recent performance (last 5, 10, 20 games)
- Home vs away splits
- Opponent defensive rating
- Days of rest
- Minutes played trend
- Team pace
- Usage rate

Model: Logistic Regression or XGBoost
```python
Input features: [avg_threes_last_5, avg_threes_last_10, is_home, 
                 opp_3pt_defense_rank, days_rest, avg_minutes]
Output: Probability of making 2+ threes
```

---

## Development Workflow

### Local Development

```bash
# Start database
docker compose up db -d

# Run backend (with hot reload)
cd backend
uvicorn main:app --reload

# Run frontend (separate terminal)
cd frontend
npm run dev

# Run tests
cd backend
python test_models.py
python test_nba_client.py
```

### With Full Docker Compose

```bash
# Start everything (database, backend, frontend, scheduler)
docker compose up

# View logs
docker compose logs -f backend

# Restart a service
docker compose restart backend

# Stop everything
docker compose down

# Reset (delete data and start fresh)
docker compose down -v
docker compose up --build
```

### Testing Strategy

1. **Unit Tests:** Test individual functions (probability calculator, parsers)
2. **Integration Tests:** Test database operations, API clients
3. **API Tests:** Test endpoints with sample data
4. **Manual Testing:** Use frontend to test full workflows

---

## Data Flow Example

### User Action: "Analyze this combo"

```
1. User selects players and props in frontend
   ↓
2. Frontend sends POST /analyze-combo request
   ↓
3. Backend receives request, validates input
   ↓
4. For each player/prop:
   a. Query database for recent game stats
   b. Calculate probability using weighted average
   ↓
5. Calculate combo probability (multiply individual probabilities)
   ↓
6. Query Kalshi markets table for current odds
   ↓
7. Calculate implied probability from Kalshi odds
   ↓
8. Calculate expected value
   ↓
9. Generate recommendation (BET/PASS based on EV threshold)
   ↓
10. Save analysis to database
   ↓
11. Return results to frontend
   ↓
12. Frontend displays results with visualizations
```

### Background Job: "Sync NBA data"

```
Scheduled every 4 hours:

1. Scheduler triggers sync_all_player_stats()
   ↓
2. For each player in database:
   a. Fetch recent games from NBA API
   b. Check which games we don't have yet
   c. Insert new game stats into database
   ↓
3. Scheduler triggers sync_nba_markets()
   ↓
4. Fetch current NBA markets from Kalshi
   ↓
5. Parse market titles to extract player/prop/threshold
   ↓
6. Update kalshi_markets table with current odds
   ↓
7. Log completion
```

---

## File Structure

```
kalshi-nba-picker/
├── docker-compose.yml              # Full app orchestration
├── docker-compose.test.yml         # Testing database only
├── .env                            # Environment variables
├── .gitignore                      # Git ignore patterns
├── README.md                       # Project documentation
├── PROJECT_PLAN.md                 # This file
│
├── backend/
│   ├── Dockerfile                  # Backend container definition
│   ├── requirements.txt            # Python dependencies
│   ├── __init__.py                 # Python package marker
│   │
│   ├── main.py                     # FastAPI application entry point
│   ├── models.py                   # SQLAlchemy database models
│   ├── database.py                 # Database connection & session management
│   ├── scheduler.py                # Background job scheduler
│   │
│   ├── nba_client.py              # NBA Stats API client
│   ├── kalshi_client.py           # Kalshi API client
│   │
│   ├── services/                   # Business logic layer
│   │   ├── __init__.py
│   │   ├── data_ingestion.py     # NBA data sync service
│   │   └── kalshi_sync.py        # Kalshi market sync service
│   │
│   ├── models/                     # Analysis & calculation models
│   │   ├── __init__.py
│   │   ├── probability_calculator.py  # Probability calculations
│   │   └── advanced_probability.py    # ML-based calculations (future)
│   │
│   ├── api/                        # API routes
│   │   ├── __init__.py
│   │   └── routes.py              # FastAPI route definitions
│   │
│   └── tests/                      # Test files
│       ├── test_models.py
│       ├── test_nba_client.py
│       ├── test_ingestion.py
│       └── test_probability.py
│
└── frontend/
    ├── Dockerfile                  # Frontend container definition
    ├── package.json               # Node dependencies
    ├── tsconfig.json              # TypeScript configuration
    ├── next.config.js             # Next.js configuration
    │
    ├── app/                       # Next.js 14 app directory
    │   ├── page.tsx              # Home page
    │   ├── layout.tsx            # Root layout
    │   ├── globals.css           # Global styles
    │   │
    │   ├── players/              # Player pages
    │   │   └── [id]/
    │   │       └── page.tsx      # Individual player page
    │   │
    │   └── analyze/              # Analysis page
    │       └── page.tsx          # Combo analysis interface
    │
    ├── components/                # React components
    │   ├── PlayerCard.tsx
    │   ├── StatChart.tsx
    │   ├── ComboBuilder.tsx
    │   ├── AnalysisResults.tsx
    │   └── RecommendationBadge.tsx
    │
    └── lib/                       # Utility functions
        ├── api.ts                # API client wrapper
        └── types.ts              # TypeScript type definitions
```

---

## Key Learning Objectives

### AI/ML Engineering Skills
1. **Feature Engineering:** Converting raw stats into predictive features
2. **Model Training:** Training classification models for probability estimation
3. **Model Evaluation:** Backtesting, accuracy metrics, calibration
4. **Production ML:** Deploying models, versioning, monitoring performance

### Software Engineering Skills
1. **API Design:** RESTful endpoints, request/response design
2. **Database Design:** Schema design, indexing, relationships, migrations
3. **Containerization:** Docker, multi-service orchestration
4. **Testing:** Unit tests, integration tests, test-driven development
5. **Deployment:** Production deployment, monitoring, logging

### Data Engineering Skills
1. **ETL Pipelines:** Extract from APIs, Transform data, Load to database
2. **Data Quality:** Validation, error handling, retry logic
3. **Scheduling:** Background jobs, cron-like scheduling
4. **Rate Limiting:** Respecting API limits, implementing backoff

---

## Potential Challenges & Solutions

### Challenge 1: NBA API Rate Limiting
**Problem:** NBA Stats API may block if too many requests
**Solution:** 
- Implement rate limiting (600ms between requests)
- Cache data aggressively
- Sync data in background, not on-demand

### Challenge 2: Player Correlation
**Problem:** Players on same team aren't independent (if team is hot, multiple players perform well)
**Solution:**
- Phase 1: Ignore (assume independence)
- Phase 4: Model correlation using historical data

### Challenge 3: Kalshi Market Parsing
**Problem:** Extracting player/prop/threshold from market title is brittle
**Solution:**
- Use regex patterns for common formats
- Manual mapping for edge cases
- Log unparseable markets for review

### Challenge 4: Data Staleness
**Problem:** NBA stats change daily, need fresh data
**Solution:**
- Background scheduler syncs every 4-6 hours
- Show "last updated" timestamp in UI
- Manual refresh button for users

### Challenge 5: Model Accuracy
**Problem:** Simple weighted average may not be accurate enough
**Solution:**
- Start simple, measure accuracy
- Iterate with more sophisticated models
- Track predictions vs actual results
- A/B test different approaches

---

## Success Metrics

### Technical Metrics
- Database query response time < 100ms
- API response time < 500ms
- NBA data sync completion < 30 minutes
- Uptime > 99%

### Model Performance Metrics
- Probability calibration (predicted 75% should hit ~75% of time)
- Brier score (lower is better)
- Log loss
- ROI if following recommendations

### User Experience Metrics
- Time to get analysis results < 2 seconds
- Mobile responsive (works on phone)
- Clear, actionable recommendations

---

## Future Enhancements (Post-MVP)

1. **Multi-Sport Support:** Add NFL, MLB, NHL props
2. **Live Betting:** Integrate in-game stats and odds
3. **Social Features:** Share combos, track friends
4. **Arbitrage Detection:** Find arbitrage opportunities across markets
5. **Portfolio Management:** Track bets, P&L, bankroll
6. **Advanced Analytics:** Player injury impact, lineup changes
7. **Custom Models:** Let users upload their own ML models
8. **API Access:** Provide API for other developers

---

## Development Timeline Estimate

### Phase 1: Foundation (Week 1-2)
- Docker setup ✓
- Database models ✓
- NBA API integration
- Basic backend endpoints
- Simple frontend

### Phase 2: Kalshi Integration (Week 3)
- Kalshi API client
- Market data sync
- Display odds in UI

### Phase 3: Probability Engine (Week 4)
- Probability calculator
- Combo analysis
- EV calculation
- Recommendations

### Phase 4: Polish & Deploy (Week 5)
- Testing
- Error handling
- Deployment
- Documentation

### Phase 5: Advanced Features (Ongoing)
- ML models
- Correlation
- Backtesting
- Iterative improvements

---

## Resources & Documentation

### NBA Stats API
- Base URL: `https://stats.nba.com/stats`
- No official docs, community-documented
- Requires headers (User-Agent, Referer)
- Rate limit: ~20 requests/minute (unofficial)

### Kalshi API
- Docs: `https://trading-api.readme.io/reference`
- Requires authentication (email/password)
- REST API with JSON responses
- Rate limits specified in docs

### Technologies Documentation
- FastAPI: https://fastapi.tiangolo.com/
- SQLAlchemy: https://docs.sqlalchemy.org/
- Next.js: https://nextjs.org/docs
- Docker: https://docs.docker.com/

---

## Notes for AI Assistant (Cursor)

This project is being built step-by-step with testing at each phase. The developer is learning:
1. AI/ML engineering concepts
2. Production development practices
3. Docker and containerization
4. Full-stack development

When assisting:
- Explain concepts clearly (developer is learning)
- Test frequently (catch issues early)
- Follow the phased approach (don't skip ahead)
- Provide working, tested code
- Focus on best practices and real-world patterns

Current status: Phase 1 - Docker and database models created, NBA client and tests in progress.
