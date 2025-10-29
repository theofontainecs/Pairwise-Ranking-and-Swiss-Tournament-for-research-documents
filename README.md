# DocArena

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)
![React](https://img.shields.io/badge/React-19.0-blue.svg)
![TypeScript](https://img.shields.io/badge/TypeScript-5.7-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

DocArena is an intelligent document ranking and classification system that leverages Large Language Models (LLMs) and Swiss tournament algorithms to evaluate and score documents based on multiple criteria. The system uses pairwise comparisons and ELO ranking to determine document quality and relevance across various dimensions.

## 🌟 Features

### Core Functionality
- **AI-Powered Document Comparison**: Uses LLM-based pairwise comparisons to evaluate documents
- **Swiss Tournament System**: Implements Swiss tournament algorithms for efficient document ranking
- **ELO Rating System**: Calculates ELO scores for each document based on comparison results
- **Multi-Criteria Evaluation**: Support for custom criteria with configurable weights
- **A/B Testing Framework**: Built-in system for testing and comparing different evaluation criteria
- **OCR Integration**: Automatic text extraction from PDF and image-based documents
- **Elasticsearch Integration**: Import and sync documents from Elasticsearch indices
- **Advanced Filtering**: Filter documents by year, organism, custom weights, and more
- **Task Management**: Asynchronous task processing for tournaments, insertions, and scoring updates

### Frontend Features
- **Modern React UI**: Built with React 19, TypeScript, and Tailwind CSS
- **Responsive Design**: Mobile-friendly interface using Radix UI components
- **Real-time Search**: Debounced search functionality for quick document discovery
- **Interactive Criteria Selection**: Toggle criteria on/off with visual feedback
- **Custom Weightings**: Configure custom weights for different evaluation profiles
- **Document Cards**: Rich document presentation with scores and metadata
- **Pagination**: Efficient browsing through large document collections

### Backend Features
- **FastAPI REST API**: High-performance async API with automatic OpenAPI documentation
- **PostgreSQL Database**: Robust relational database with multi-schema architecture
- **Database Migrations**: Alembic-based migrations for version control
- **Modular Architecture**: Clean separation of concerns (routers, CRUD, schemas)
- **Test Suite**: Comprehensive pytest-based testing with coverage reports

## 🏗️ Architecture

The system consists of three main components:

### 1. **Backend** (`backend/acta-backend/`)
- **API Server (`app/`)**: FastAPI application serving RESTful endpoints
- **Cron Jobs (`cron/`)**: Scheduled tasks for document processing, tournaments, and scoring
- **Database Layer**: SQLAlchemy models with PostgreSQL
- **LLM Integration**: OpenAI and Mistral AI connectors for document comparison
- **OCR Processing**: Docling-based document text extraction

### 2. **Frontend** (`frontend/acta-frontend/`)
- **React Application**: Modern SPA with React Router
- **Component Library**: Reusable UI components with Radix UI
- **State Management**: React hooks for local state
- **API Integration**: Fetch-based communication with backend

### 3. **Toolbox** (`toolbox/acta-toolbox/`)
- **CLI Tools**: Command-line utilities for data import and processing
- **Document Import**: Elasticsearch to PostgreSQL data migration
- **Tournament Management**: Swiss tournament execution
- **OCR Queue Management**: Batch processing of documents

## 📋 Prerequisites

### Backend
- Python 3.10 or higher
- PostgreSQL 12+
- uv (Python package manager)

### Frontend
- Node.js 18+
- pnpm 8+

### Optional Services
- Elasticsearch (for document import)
- Docling service (for OCR processing)
- OpenAI API or Mistral AI API (for LLM comparisons)

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/your-repo.git
cd your-repo
```

### 2. Backend Setup

```bash
cd backend/acta-backend

# Install dependencies with uv
uv sync

# Create environment file
cat > .env << EOF
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
DOCLING_URL=http://localhost:8080
ELASTIC_URL=http://localhost:9200
ELASTIC_USER=elastic
ELASTIC_PASSWORD=your_password
ELASTIC_INDEX_NAME=your_index
ARISTOTE_API_URL=https://api.openai.com/v1
ARISTOTE_API_KEY=your_openai_api_key
ARISTOTE_MODEL_NAME=gpt-4
TARGET_HOUR=8
TARGET_MINUTE=0
EOF

# Run database migrations
uv run alembic upgrade head
```

### 3. Frontend Setup

```bash
cd frontend/acta-frontend

# Install dependencies
pnpm install

# Create environment file (if needed)
echo "VITE_API_URL=http://localhost:8000" > .env
```

### 4. Toolbox Setup (Optional)

```bash
cd toolbox/acta-toolbox

# Install dependencies
uv sync

# Configure your environment
# Create .env with DATABASE_URL and other required variables
```

## 🎯 Usage

### Starting the Backend

```bash
cd backend/acta-backend

# Development mode (with hot reload)
uv run poe dev

# Production mode
uv run poe start
```

The API will be available at `http://localhost:8000`  
API documentation: `http://localhost:8000/docs`

### Starting the Frontend

```bash
cd frontend/acta-frontend

# Development mode
pnpm run dev

# Build for production
pnpm run build

# Preview production build
pnpm run preview
```

The frontend will be available at `http://localhost:5173`

### Running Cron Jobs

```bash
cd backend/acta-backend

# Import documents from Elasticsearch
uv run python -m cron.main import --batch-size 50

# Run OCR on documents
uv run python -m cron.main run-ocr 10

# Run a Swiss tournament
uv run python -m cron.main run-tournament <task-id>

# Update scores for a criterion
uv run python -m cron.main update-scores <criterion-id>

# Run document insertion
uv run python -m cron.main run-insertion <task-id>
```

### Using the Toolbox

```bash
cd toolbox/acta-toolbox

# Import documents from Elasticsearch
python main.py import

# Select files for tournament
python main.py select-files 100

# Run OCR on selected files
python main.py run-ocr 10

# Run tournament on a criterion
python main.py run-tournament <criterion-alias> --rounds 9
```

## 🧪 Testing

### Backend Tests

```bash
cd backend/acta-backend

# Run all tests
uv run poe test

# Run tests with coverage
uv run poe test-cov

# Run specific test file
uv run pytest tests/test_documents.py
```

### Frontend Tests

```bash
cd frontend/acta-frontend

# Run Playwright tests
pnpm run test
```

## 🗄️ Database Schema

The database uses a multi-schema architecture:

### `library` Schema
- **publications**: Publication metadata (title, authors, organisms, year)
- **documents**: Document files linked to publications
- **tags**: Categorization tags
- **publications_tags**: Many-to-many relationship

### `ranking` Schema
- **criterion**: Evaluation criteria with prompts
- **weighting**: Weighting profiles
- **weighting_criterion**: Criteria weights for each profile
- **historique_duels**: History of pairwise comparisons
- **score_documents**: ELO scores and normalized scores per document/criterion

### `ab_test` Schema
- **test_criterion**: Test versions of criteria
- **selected_docs_test**: Documents selected for testing
- **historique_duels_test**: Test comparison history
- **score_document_test**: Test scores

### `task` Schema
- **tournament_task**: Tournament execution tasks
- **insertion_task**: Document insertion tasks
- **test_task**: A/B test execution tasks

## 📁 Project Structure

```
project-root/
├── backend/acta-backend/
│   ├── app/                      # FastAPI application
│   │   ├── routers/             # API endpoints
│   │   ├── crud/                # Database operations
│   │   ├── schemas/             # Pydantic models
│   │   └── utils/               # Helper functions
│   ├── cron/                    # Background jobs
│   │   ├── controller/          # Database controllers
│   │   ├── elastic/             # Elasticsearch integration
│   │   ├── llm/                 # LLM connectors and comparators
│   │   ├── ocr/                 # OCR processing
│   │   └── ranking/             # Tournament and ranking logic
│   ├── database/                # SQLAlchemy models
│   ├── settings/                # Configuration
│   ├── tests/                   # Test suite
│   └── alembic/                 # Database migrations
├── frontend/acta-frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── lib/                 # Utilities
│   │   └── types.ts             # TypeScript types
│   └── tests/                   # Playwright tests
└── toolbox/acta-toolbox/
    ├── database/                # Database controllers
    ├── docling/                 # OCR processing
    ├── elastic/                 # Elasticsearch connector
    ├── tournament/              # Tournament logic
    └── utils/                   # Utility functions
```

## 🔧 Configuration

### Backend Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `DOCLING_URL` | OCR service endpoint | No |
| `ELASTIC_URL` | Elasticsearch URL | No |
| `ELASTIC_USER` | Elasticsearch username | No |
| `ELASTIC_PASSWORD` | Elasticsearch password | No |
| `ELASTIC_INDEX_NAME` | Elasticsearch index name | No |
| `ARISTOTE_API_URL` | LLM API endpoint | No |
| `ARISTOTE_API_KEY` | LLM API key | No |
| `ARISTOTE_MODEL_NAME` | LLM model name | No |
| `TARGET_HOUR` | Scheduled task hour | No |
| `TARGET_MINUTE` | Scheduled task minute | No |

### Frontend Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_URL` | Backend API URL | `http://localhost:8000` |

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Quality

```bash
# Backend linting and formatting
cd backend/acta-backend
uv run poe lint
uv run poe format

# Frontend linting
cd frontend/acta-frontend
pnpm run lint
```

## 📝 API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation powered by Swagger UI.

### Key Endpoints

- `GET /documents` - List documents with filtering and pagination
- `GET /documents/{id}` - Get document details
- `GET /criteria` - List all evaluation criteria
- `GET /weightings` - List weighting profiles
- `GET /weightings/{id}` - Get weighting details
- `POST /tasks/tournament` - Create tournament task
- `POST /tasks/insertion` - Create insertion task
- `GET /tags` - List all tags

## 🔬 How It Works

### Document Ranking Process

1. **Import**: Documents are imported from Elasticsearch or uploaded directly
2. **OCR**: Text content is extracted from PDF/image documents using Docling
3. **Tournament Creation**: A Swiss tournament task is created for a specific criterion
4. **Pairwise Comparisons**: Documents are compared in pairs using LLM
5. **ELO Calculation**: ELO scores are updated based on comparison results
6. **Normalization**: Final scores are calculated and normalized (0-100 scale)
7. **Ranking**: Documents are ranked based on weighted scores across criteria

### Swiss Tournament Algorithm

The system uses a Swiss tournament system where:
- Documents are matched based on similar ELO ratings
- Each document competes in multiple rounds
- No document faces the same opponent twice
- Winners gain ELO points; losers lose points
- The tournament converges to accurate rankings efficiently

### A/B Testing

Test different criteria prompts by:
1. Creating a test criterion with alternative prompt
2. Selecting a subset of documents for testing
3. Running test tournaments with both original and test criteria
4. Comparing results to determine which performs better

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- Your Name - Initial work

## 🙏 Acknowledgments

- FastAPI for the excellent web framework
- React and Vite for the modern frontend tooling
- Radix UI for accessible component primitives
- OpenAI and Mistral AI for LLM capabilities
- The open-source community

## 📞 Support

For questions or issues, please open an issue on GitHub.

---

Built with ❤️ for intelligent document analysis

