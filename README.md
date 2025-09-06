# Text Analyzer Backend

A modern Python backend system for text analysis and word frequency computation, built with FastAPI, PostgreSQL, Celery, and Redis.

## Features

- **User Management**: Secure user registration and JWT-based authentication
- **Text Analysis**: Submit paragraphs and compute word frequencies
- **Efficient Search**: Find top paragraphs where specific words occur most frequently
- **Background Processing**: Celery-powered async text processing for large submissions
- **Containerized**: Docker and Docker Compose for easy deployment
- **Well-Tested**: Comprehensive test suite with pytest
- **API Documentation**: Automatic OpenAPI/Swagger documentation

## Tech Stack

- **Framework**: FastAPI 0.104+ (Python 3.11+)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Background Tasks**: Celery with Redis broker
- **Authentication**: JWT tokens with bcrypt password hashing
- **Containerization**: Docker & Docker Compose
- **Testing**: pytest with SQLite in-memory database
- **Migration**: Alembic for database migrations

## Project Structure

```
text_analyzer_backend/
├── app/                          # Application code
│   ├── api/                      # API endpoints
│   │   └── endpoints/            # Route definitions
│   ├── core/                     # Core functionality (config, security)
│   ├── db/                       # Database configuration
│   ├── models/                   # SQLAlchemy models
│   ├── schemas/                  # Pydantic schemas
│   ├── services/                 # Business logic
│   ├── tasks/                    # Celery background tasks
│   └── main.py                   # FastAPI application
├── tests/                        # Test files
├── alembic/                      # Database migrations
├── docker-compose.yml            # Docker services
├── Dockerfile                    # Container definition
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)

### Using Docker (Recommended)

1. **Clone and setup the project:**
   ```bash
   git clone <your-repo-url>
   cd text_analyzer_backend
   ```

2. **Start all services:**
   ```bash
   docker-compose up -d --build
   ```

   This will start:
   - FastAPI app on http://localhost:8000
   - PostgreSQL database on localhost:5432
   - Redis on localhost:6379
   - Celery worker for background processing
   - Flower (Celery monitoring) on http://localhost:5555

3. **Run database migrations:**
   ```bash
   docker-compose exec web alembic upgrade head
   ```

4. **Access the API:**
   - API: http://localhost:8000
   - Interactive API docs: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc
   - Celery monitoring: http://localhost:5555

### Local Development Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

3. **Start PostgreSQL and Redis:**
   ```bash
   # Using Docker for just the services
   docker run -d -p 5432:5432 -e POSTGRES_DB=text_analyzer_db -e POSTGRES_USER=text_analyzer -e POSTGRES_PASSWORD=password postgres:15-alpine
   docker run -d -p 6379:6379 redis:7-alpine
   ```

4. **Run migrations:**
   ```bash
   alembic upgrade head
   ```

5. **Start the application:**
   ```bash
   uvicorn app.main:app --reload
   ```

6. **Start Celery worker (in another terminal):**
   ```bash
   celery -A app.tasks.celery_app worker --loglevel=info
   ```

## API Usage

### Authentication

1. **Register a new user:**
   ```bash
   curl -X POST "http://localhost:8000/auth/register" \
        -H "Content-Type: application/json" \
        -d '{"username":"testuser","email":"test@example.com","password":"testpass123"}'
   ```

2. **Login to get access token:**
   ```bash
   curl -X POST "http://localhost:8000/auth/login" \
        -H "Content-Type: application/x-www-form-urlencoded" \
        -d "username=testuser&password=testpass123"
   ```

3. **Use the token for authenticated requests:**
   ```bash
   curl -X GET "http://localhost:8000/users/me" \
        -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
   ```

### Text Submission and Analysis

1. **Submit paragraphs for analysis:**
   ```bash
   curl -X POST "http://localhost:8000/submissions/" \
        -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
        -H "Content-Type: application/json" \
        -d '{
          "title": "My Analysis",
          "paragraphs": [
            "The quick brown fox jumps over the lazy dog.",
            "A fox is a clever animal that lives in the forest.",
            "Brown foxes are known for their intelligence."
          ]
        }'
   ```

2. **Search for words in your submissions:**
   ```bash
   curl -X GET "http://localhost:8000/analysis/search/fox?limit=10" \
        -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
   ```

3. **Get word statistics:**
   ```bash
   curl -X GET "http://localhost:8000/analysis/stats/words" \
        -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
   ```

## Running Tests

### Using Docker
```bash
docker-compose exec web python -m pytest
```

### Local Testing
```bash
pytest
```

### Test Coverage
```bash
pytest --cov=app --cov-report=html
```

## Database Migrations

### Create a new migration
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback migrations
```bash
alembic downgrade -1
```

## Monitoring

- **Application logs:** `docker-compose logs -f web`
- **Celery monitoring:** http://localhost:5555 (Flower dashboard)
- **Database monitoring:** Connect to PostgreSQL on localhost:5432

## Configuration

Key environment variables (see `.env` file):

- `DATABASE_URL`: PostgreSQL connection string
- `CELERY_BROKER_URL`: Redis URL for Celery broker
- `CELERY_RESULT_BACKEND`: Redis URL for Celery results
- `SECRET_KEY`: JWT token signing key
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time

## Performance Considerations

- **Word Frequency Indexing**: Uses composite database indexes for efficient lookups
- **Background Processing**: Large text submissions are processed asynchronously
- **Database Optimization**: Proper indexing on user_id, word, and frequency columns
- **Connection Pooling**: SQLAlchemy connection pool for database efficiency

## Security Features

- **Password Hashing**: bcrypt with salt rounds
- **JWT Tokens**: Stateless authentication with expiration
- **CORS Protection**: Configured for specific origins
- **Input Validation**: Pydantic models for request/response validation
- **SQL Injection Protection**: SQLAlchemy ORM prevents direct SQL injection

## Production Deployment

1. **Environment Setup:**
   - Set `DEBUG=False`
   - Use strong `SECRET_KEY`
   - Configure proper PostgreSQL instance
   - Set up Redis cluster for high availability

2. **Scaling:**
   - Run multiple FastAPI instances behind a load balancer
   - Scale Celery workers horizontally
   - Use PostgreSQL read replicas for read-heavy workloads

3. **Monitoring:**
   - Set up logging aggregation (e.g., ELK stack)
   - Monitor with Prometheus + Grafana
   - Set up alerts for critical errors

## Contributing

1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License - see LICENSE file for details.
