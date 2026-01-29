# Dandy - AI Dungeon Master

An AI-powered tool that parses D&D module PDFs into a graph database, representing locations as nodes and connections (doors, passages, etc.) as edges.

## Features

- **PDF Parsing**: Upload D&D module PDFs and extract text content
- **AI-Powered Extraction**: Uses Claude AI to identify locations, connections, monsters, treasure, and more
- **Graph Database**: Stores location data in Neo4j for powerful graph queries
- **Path Finding**: Find shortest paths between locations
- **Visualization Ready**: Export graph data for visualization libraries

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   FastAPI       │────▶│  Claude AI      │────▶│    Neo4j        │
│   REST API      │     │  (Extraction)   │     │  Graph DB       │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │                                               │
        ▼                                               ▼
┌─────────────────┐                         ┌─────────────────┐
│   PDF Parser    │                         │  Location Graph │
│   (PyMuPDF)     │                         │  Visualization  │
└─────────────────┘                         └─────────────────┘
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Nuxt 4, Vue 3, TailwindCSS, D3.js |
| Backend | Python 3.11+, FastAPI |
| Graph Database | Neo4j 5.x |
| PDF Processing | PyMuPDF (fitz) |
| AI/LLM | Anthropic Claude API |
| Task Queue | Celery + Redis |
| Relational DB | PostgreSQL |

## Quick Start

### Prerequisites

- Python 3.11+
- Docker and Docker Compose
- Anthropic API key

### 1. Clone and Setup

```bash
git clone <repository-url>
cd dandy-master

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your Anthropic API key
# ANTHROPIC_API_KEY=your-api-key-here
```

### 3. Start Services

```bash
# Start Neo4j, PostgreSQL, and Redis
docker-compose up -d

# Wait for services to be healthy
docker-compose ps
```

### 4. Run the Backend

```bash
# Start the FastAPI server
uvicorn app.main:app --reload

# API will be available at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

### 5. Run the Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev

# Frontend will be available at http://localhost:3000
```

## Frontend

The Nuxt 4 frontend provides:

- **Campaign Management**: Create and manage D&D campaigns
- **Module Upload**: Upload PDF modules and track parsing progress
- **Graph Visualization**: Interactive D3.js dungeon map with:
  - Drag and zoom controls
  - Color-coded nodes (monsters, treasure, traps)
  - Click to view location details
- **Location Details**: View full location info including read-aloud text

### Screenshots

The UI features a dark fantasy theme with:
- Interactive node graph of dungeon locations
- Side panel showing location details
- List view alternative for all locations

## API Usage

### Create a Campaign

```bash
curl -X POST http://localhost:8000/api/v1/campaigns \
  -H "Content-Type: application/json" \
  -d '{"name": "Curse of Strahd", "description": "Gothic horror campaign"}'
```

### Create a Module

```bash
curl -X POST http://localhost:8000/api/v1/campaigns/{campaign_id}/modules \
  -H "Content-Type: application/json" \
  -d '{"name": "Death House", "description": "Introductory adventure"}'
```

### Upload Module PDF

```bash
curl -X POST http://localhost:8000/api/v1/modules/{module_id}/upload \
  -F "file=@/path/to/module.pdf"
```

### Get Location Graph

```bash
curl http://localhost:8000/api/v1/modules/{module_id}/graph
```

### Find Path Between Locations

```bash
curl "http://localhost:8000/api/v1/locations/{from_id}/path/{to_id}?avoid_hidden=true"
```

## Graph Schema

### Nodes

- **Campaign**: Top-level container for modules
- **Module**: A D&D module/adventure
- **Location**: A room, area, or place in the module

### Relationships

- `(Campaign)-[:HAS_MODULE]->(Module)`
- `(Module)-[:HAS_LOCATION]->(Location)`
- `(Location)-[:CONNECTS_TO]->(Location)`

### Location Properties

| Property | Description |
|----------|-------------|
| name | Location name |
| number | Location number from module |
| description | Full DM description |
| features | Notable features |
| monsters | Creatures present |
| treasure | Valuables |
| traps | Traps present |
| npcs | Non-player characters |
| read_aloud_text | Boxed text for players |

### Connection Properties

| Property | Description |
|----------|-------------|
| connection_type | door, passage, stairs, etc. |
| is_locked | Whether locked |
| is_hidden | Whether secret |
| is_one_way | Whether one-directional |

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
ruff check --fix .
ruff format .
```

### Type Checking

```bash
mypy app
```

## Neo4j Browser

Access the Neo4j browser at http://localhost:7474 (user: neo4j, password: password)

Example Cypher queries:

```cypher
-- View all locations in a module
MATCH (m:Module {name: "Death House"})-[:HAS_LOCATION]->(l)
RETURN l

-- Find connected locations
MATCH (l1:Location)-[c:CONNECTS_TO]->(l2:Location)
RETURN l1.name, c.connection_type, l2.name

-- Find shortest path
MATCH path = shortestPath(
  (a:Location {number: "1"})-[:CONNECTS_TO*]-(b:Location {number: "10"})
)
RETURN path
```

## License

MIT
