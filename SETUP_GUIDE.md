# Setup Guide

This guide provides step-by-step instructions for setting up the Text Analyzer Backend on different environments.

## Table of Contents

1. [Quick Start with Docker](#quick-start-with-docker)
2. [Local Development Setup](#local-development-setup)
3. [Production Deployment](#production-deployment)
4. [Troubleshooting](#troubleshooting)

## Quick Start with Docker

### Prerequisites
- Docker Engine 20.0+
- Docker Compose 1.28+

### Step 1: Get the Code
```bash
git clone <repository-url>
cd text_analyzer_backend
```

### Step 2: Environment Configuration
```bash
# Copy the environment file
cp .env .env.local

# Edit the environment file if needed
nano .env
```

Default `.env` configuration should work for Docker setup.

### Step 3: Start All Services
```bash
# Build and start all services
docker-compose up -d --build

# Check if all services are running
docker-compose ps
```

You should see the following services running:
- `web` (FastAPI application)
- `db` (PostgreSQL database)
- `redis` (Redis cache/broker)
- `celery_worker` (Background task processor)
- `flower` (Celery monitoring)

### Step 4: Initialize Database
```bash
# Run database migrations
docker-compose exec web alembic upgrade head

# Verify the migration
docker-compose exec web alembic current
```

### Step 5: Verify Installation
```bash
# Test API health
curl http://localhost:8000/health

# Access interactive API documentation
# Open http://localhost:8000/docs in your browser

# Check Celery monitoring
# Open http://localhost:5555 in your browser
```

## Local Development Setup

### Prerequisites
- Python 3.11+
- PostgreSQL 13+
- Redis 6+
- Git

### Step 1: Python Environment
```bash
# Clone the repository
git clone <repository-url>
cd text_analyzer_backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scriptsctivate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Database Setup
```bash
# Install PostgreSQL (Ubuntu/Debian)
sudo apt update
sudo apt install postgresql postgresql-contrib

# Install PostgreSQL (macOS with Homebrew)
brew install postgresql
brew services start postgresql

# Install PostgreSQL (Windows)
# Download from https://www.postgresql.org/download/windows/

# Create database and user
sudo -u postgres psql
CREATE DATABASE text_analyzer_db;
CREATE USER text_analyzer WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE text_analyzer_db TO text_analyzer;
\q
```

### Step 3: Redis Setup
```bash
# Install Redis (Ubuntu/Debian)
sudo apt install redis-server
sudo systemctl start redis-server

# Install Redis (macOS with Homebrew)
brew install redis
brew services start redis

# Install Redis (Windows)
# Use Docker: docker run -d -p 6379:6379 redis:7-alpine
```

### Step 4: Environment Configuration
```bash
# Copy and edit environment file
cp .env .env.local
nano .env

# Update DATABASE_URL if needed
DATABASE_URL=postgresql://text_analyzer:password@localhost:5432/text_analyzer_db
```

### Step 5: Database Migration
```bash
# Initialize Alembic (if not already done)
alembic init alembic

# Run migrations
alembic upgrade head
```

### Step 6: Start Services
```bash
# Terminal 1: Start FastAPI
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Start Celery Worker
celery -A app.tasks.celery_app worker --loglevel=info

# Terminal 3: Start Flower (optional)
celery -A app.tasks.celery_app flower --port=5555
```

### Step 7: Run Tests
```bash
# Run all tests
pytest

# Run tests with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py -v
```

## Production Deployment

### Environment Preparation

1. **Server Requirements:**
   - Ubuntu 20.04+ or similar Linux distribution
   - 2+ CPU cores
   - 4GB+ RAM
   - 20GB+ disk space

2. **Install Docker:**
   ```bash
   # Install Docker
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh

   # Install Docker Compose
   sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
   sudo chmod +x /usr/local/bin/docker-compose
   ```

### Production Configuration

1. **Environment Variables:**
   ```bash
   # Create production environment file
   cat > .env.prod << EOF
   DATABASE_URL=postgresql://text_analyzer:SECURE_PASSWORD@db:5432/text_analyzer_db
   CELERY_BROKER_URL=redis://redis:6379/0
   CELERY_RESULT_BACKEND=redis://redis:6379/0
   SECRET_KEY=VERY_SECURE_SECRET_KEY_CHANGE_THIS
   DEBUG=False
   ACCESS_TOKEN_EXPIRE_MINUTES=60
   EOF
   ```

2. **Docker Compose Override:**
   ```yaml
   # docker-compose.prod.yml
   version: '3.8'

   services:
     web:
       environment:
         - DEBUG=False
       restart: unless-stopped

     db:
       environment:
         - POSTGRES_PASSWORD=SECURE_PASSWORD
       volumes:
         - postgres_data_prod:/var/lib/postgresql/data
       restart: unless-stopped

     redis:
       restart: unless-stopped

     celery_worker:
       restart: unless-stopped

   volumes:
     postgres_data_prod:
   ```

3. **Start Production Services:**
   ```bash
   # Start with production configuration
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

   # Run migrations
   docker-compose exec web alembic upgrade head
   ```

### Reverse Proxy Setup (Nginx)

1. **Install Nginx:**
   ```bash
   sudo apt update
   sudo apt install nginx
   ```

2. **Configure Nginx:**
   ```bash
   # Create Nginx configuration
   sudo nano /etc/nginx/sites-available/text-analyzer
   ```

   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

3. **Enable Site:**
   ```bash
   sudo ln -s /etc/nginx/sites-available/text-analyzer /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

### SSL Certificate (Let's Encrypt)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Monitoring and Logging

1. **Application Logs:**
   ```bash
   # View logs
   docker-compose logs -f web
   docker-compose logs -f celery_worker

   # Save logs to file
   docker-compose logs > app.log
   ```

2. **Database Backup:**
   ```bash
   # Create backup script
   cat > backup.sh << 'EOF'
   #!/bin/bash
   DATE=$(date +%Y%m%d_%H%M%S)
   docker-compose exec -T db pg_dump -U text_analyzer text_analyzer_db > backup_$DATE.sql
   EOF

   chmod +x backup.sh

   # Schedule daily backups
   crontab -e
   # Add: 0 2 * * * /path/to/backup.sh
   ```

## Troubleshooting

### Common Issues

#### 1. Database Connection Error
```bash
# Check if PostgreSQL is running
docker-compose ps db
docker-compose logs db

# Test database connection
docker-compose exec web python -c "
from app.db.session import engine
try:
    engine.connect()
    print('Database connection successful')
except Exception as e:
    print(f'Database connection failed: {e}')
"
```

#### 2. Celery Worker Not Starting
```bash
# Check Celery worker logs
docker-compose logs celery_worker

# Test Redis connection
docker-compose exec redis redis-cli ping

# Restart Celery worker
docker-compose restart celery_worker
```

#### 3. Permission Denied Errors
```bash
# Fix file permissions
sudo chown -R $USER:$USER .
chmod +x scripts/*.sh

# Fix Docker socket permissions (if needed)
sudo usermod -aG docker $USER
newgrp docker
```

#### 4. Port Already in Use
```bash
# Check what's using the port
sudo lsof -i :8000
sudo lsof -i :5432

# Kill the process if needed
sudo kill -9 <PID>

# Or use different ports in docker-compose.yml
```

#### 5. Database Migration Issues
```bash
# Check migration status
docker-compose exec web alembic current
docker-compose exec web alembic history

# Reset migrations (WARNING: This will lose data)
docker-compose exec web alembic downgrade base
docker-compose exec web alembic upgrade head

# Manual migration
docker-compose exec web alembic revision --autogenerate -m "Fix migration"
docker-compose exec web alembic upgrade head
```

### Performance Optimization

#### 1. Database Optimization
```sql
-- Connect to PostgreSQL
docker-compose exec db psql -U text_analyzer -d text_analyzer_db

-- Check database size
SELECT pg_size_pretty(pg_database_size('text_analyzer_db'));

-- Analyze tables
ANALYZE;

-- Check slow queries
SELECT query, mean_time, calls 
FROM pg_stat_statements 
ORDER BY mean_time DESC LIMIT 10;
```

#### 2. Redis Optimization
```bash
# Check Redis memory usage
docker-compose exec redis redis-cli info memory

# Monitor Redis operations
docker-compose exec redis redis-cli monitor
```

#### 3. Application Monitoring
```bash
# Check application metrics
curl http://localhost:8000/health

# Monitor Celery tasks
# Open http://localhost:5555 in browser
```

### Getting Help

1. **Check Logs First:**
   ```bash
   docker-compose logs --tail=100 web
   docker-compose logs --tail=100 celery_worker
   ```

2. **Verify Configuration:**
   ```bash
   # Test environment variables
   docker-compose exec web python -c "
   from app.core.config import settings
   print(f'Database URL: {settings.database_url}')
   print(f'Redis URL: {settings.celery_broker_url}')
   "
   ```

3. **Test API Endpoints:**
   ```bash
   # Health check
   curl -v http://localhost:8000/health

   # Test registration
   curl -X POST "http://localhost:8000/auth/register"         -H "Content-Type: application/json"         -d '{"username":"test","email":"test@test.com","password":"test123"}'
   ```

If you encounter issues not covered here, please check the project's issue tracker or create a new issue with detailed error logs.
