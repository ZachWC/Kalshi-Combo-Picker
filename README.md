# Kalshi NBA Combo Picker

An AI-powered application that analyzes NBA player prop bets on Kalshi to identify positive expected value (+EV) opportunities.

## Project Status

**Phase 1: Foundation** ✅ COMPLETE
- ✅ Docker setup with PostgreSQL
- ✅ Database models and schema
- ✅ NBA Stats API integration
- ✅ Data ingestion pipeline
- ✅ Basic probability calculator (simple weighted average)
- ✅ FastAPI endpoints for player data
- ✅ Simple frontend to view players and stats

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)

### Environment Setup

1. Create a `.env` file in the root directory:
```env
# Database
POSTGRES_DB=nba_picker
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password_here
DATABASE_URL=postgresql://postgres:your_password_here@db:5432/nba_picker

# API Ports
API_PORT=8000
FRONTEND_PORT=3000

# Kalshi API (optional for Phase 1)
KALSHI_EMAIL=
KALSHI_PASSWORD=
```

### Running with Docker Compose

```bash
# Start all services (database, backend, frontend)
docker compose up

# Or run in detached mode
docker compose up -d

# View logs
docker compose logs -f backend
docker compose logs -f frontend

# Stop all services
docker compose down

# Reset database (delete all data)
docker compose down -v
```

### Running Locally (Development)

#### Backend
```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Start database
docker compose up db -d

# Run backend
uvicorn main:app --reload
```

Backend will be available at `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

#### Frontend
```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will be available at `http://localhost:3000`

## Initial Setup

1. **Start the database:**
   ```bash
   docker compose up db -d
   ```

2. **Sync players from NBA API:**
   - Visit `http://localhost:8000/docs` and use the `/sync-players` endpoint
   - Or use the frontend: Click "Sync Players from NBA API" button

3. **Sync player stats (optional):**
   - Use the `/sync-stats` endpoint to fetch recent game statistics
   - This may take a while as it fetches data for all players

## API Endpoints

### Player Endpoints
- `GET /players` - List all players (supports `?team=XXX&limit=100`)
- `GET /players/{player_id}/stats` - Get recent stats for a player
- `POST /sync-players` - Sync players from NBA API
- `POST /sync-stats` - Sync game stats (supports `?player_id=X&games_limit=20`)

### Analysis Endpoints
- `POST /analyze-combo` - Calculate probabilities for a combo of props

See `http://localhost:8000/docs` for interactive API documentation.

## Project Structure

```
kalshi-nba-picker/
├── backend/              # FastAPI Python backend
│   ├── main.py          # FastAPI application
│   ├── models.py        # Database models
│   ├── database.py      # Database connection
│   ├── nba_client.py    # NBA Stats API client
│   ├── services/        # Business logic
│   └── models/          # Probability calculators
├── frontend/            # Next.js React frontend
│   └── app/            # Next.js app directory
└── docker-compose.yml   # Docker orchestration
```

## Next Steps (Phase 2)

- [ ] Kalshi API integration
- [ ] Sync Kalshi market data
- [ ] Parse market titles
- [ ] Display current odds in UI

## Development

### Testing
```bash
# Backend tests (when available)
cd backend
python -m pytest

# Frontend tests (when available)
cd frontend
npm test
```

### Database Migrations
Currently using SQLAlchemy's `create_all()`. For production, consider using Alembic for migrations.

## License

MIT

