# FastAPI Template

## Project Setup

### 1. Initial Setup

```bash
# Clone repository
git clone <repository-url>
cd fast-api-template

# Copy environment file
cp .env.example .env

# Build and start containers
docker-compose up --build -d

# Run initial migrations
docker exec -it fast-api-template alembic upgrade head
```

### Running Tests

```bash
# Run all tests
docker exec -it fast-api-template poetry run pytest

# Run with coverage
docker exec -it fast-api-template poetry run pytest --cov=src

# Run specific test file
docker exec -it fast-api-template poetry run pytest tests/test_users.py

# Run tests with verbose output
docker exec -it fast-api-template poetry run pytest -v
```

### Code Quality

```bash
# Type checking with mypy
docker exec -it fast-api-template poetry run mypy src

# Linting with ruff
docker exec -it fast-api-template poetry run ruff check
```

## Poetry Commands with Docker

### 1. Basic Poetry Commands

```bash
# Show current dependencies
docker exec -it fast-api-template poetry show

# Show dependency tree
docker exec -it fast-api-template poetry show --tree

# Check for outdated packages
docker exec -it fast-api-template poetry show --outdated
```

### 2. Adding Dependencies

```bash
# Add single package
docker exec -it fast-api-template poetry add fastapi

# Add package with extras
docker exec -it fast-api-template poetry add "pydantic[email]"

# Add multiple packages
docker exec -it fast-api-template poetry add fastapi uvicorn sqlalchemy

# Add package with version constraint
docker exec -it fast-api-template poetry add "fastapi>=0.100.0"
```

#### Development Dependencies

```bash
# Add to dev group
docker exec -it fast-api-template poetry add --group dev pytest

# Add multiple dev packages
docker exec -it fast-api-template poetry add --group dev pytest pytest-asyncio black

# Add with extras to dev group
docker exec -it fast-api-template poetry add --group dev "pytest[asyncio]"
```

### 3. Removing Dependencies

```bash
# Remove main dependency
docker exec -it fast-api-template poetry remove fastapi

# Remove dev dependency
docker exec -it fast-api-template poetry remove --group dev pytest
```

### 4. Installing Dependencies

```bash
# Install all dependencies (including dev)
docker exec -it fast-api-template poetry install

# Install only main dependencies
docker exec -it fast-api-template poetry install --only main

# Install without dev dependencies
docker exec -it fast-api-template poetry install --without dev
```

### 5. Updating Dependencies

```bash
# Update all dependencies
docker exec -it fast-api-template poetry update

# Update specific package
docker exec -it fast-api-template poetry update fastapi

# Update dev dependencies only
docker exec -it fast-api-template poetry update --only dev
```

### 6. Lock File Management

```bash
# Generate lock file without installing
docker exec -it fast-api-template poetry lock

# Update lock file
docker exec -it fast-api-template poetry lock --no-update

# Check lock file consistency
docker exec -it fast-api-template poetry check
```

### 7. Virtual Environment Commands

```bash
# Show virtual environment info
docker exec -it fast-api-template poetry env info

# Show virtual environment path
docker exec -it fast-api-template poetry env info --path

# Run command in virtual environment
docker exec -it fast-api-template poetry run python --version

# Run script
docker exec -it fast-api-template poetry run python src/main.py
```

## Basic Alembic Commands

### 1. Initialize Alembic (one-time setup)

```bash
alembic init migration
```

### 2. Create a new migration

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "description of changes"

## Create empty migration file
alembic revision -m "description of changes"

```

### 3. Apply migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Apply specific migration
alembic upgrade <revision_id>

# Apply next migration only
alembic upgrade +1
```

### 4. Rollback migrations

```bash
# Rollback to previous migration
alembic downgrade -1

# Rollback to specific migration
alembic downgrade <revision_id>

# Rollback all migrations
alembic downgrade base
```

### 5. Check migration status

```bash
# Show current migration version
alembic current

# Show migration history
alembic history

# Show pending migrations
alembic show <revision_id>
```

### Docker Commands

If using Docker:

```bash
# Create migration
docker exec -it <container_name> alembic revision --autogenerate -m "migration description"

# Apply migrations
docker exec -it <container_name> alembic upgrade head

# Check status
docker exec -it <container_name> alembic current
```


### Configuration Setup

#### 1. alembic.ini

```ini
[alembic]
script_location = %(here)s/migration
sqlalchemy.url = postgresql://user:pass@localhost/dbname
# Comment out if using env.py for URL configuration
```

#### 2. env.py configuration

```python
import os
from alembic import context
from src.models.base import TimestampedBase
from src.models.users import User  # Import all models

# Configure database URL from environment
database_url = os.getenv("DATABASE_URL")
if database_url:
    # Convert async URL to sync for Alembic
    if database_url.startswith("postgresql+asyncpg://"):
        database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")
    config.set_main_option("sqlalchemy.url", database_url)

# Set target metadata
target_metadata = TimestampedBase.metadata
```

### Best Practices

#### 1. Model Import Strategy

```python
# Option 1: Import all models in env.py
from src.models.users import User
from src.models.products import Product

# Option 2: Create models/__init__.py
# In src/models/__init__.py:
from .base import TimestampedBase
from .users import User
from .products import Product

# In env.py:
from src.models import *
```

#### 2. Migration Workflow

```bash
# 1. Make model changes
# 2. Generate migration
alembic revision --autogenerate -m "add user table"

# 3. Review generated migration file
# 4. Apply migration
alembic upgrade head

# 5. Test rollback (optional)
alembic downgrade -1
alembic upgrade head
```

#### 3. Common Migration Operations

Add table:

```python
def upgrade():
    op.create_table('users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False),
    )
```

Add column:

```python
def upgrade():
    op.add_column('users', sa.Column('phone', sa.String(20)))
```

Drop column:

```python
def upgrade():
    op.drop_column('users', 'phone')
```

Add index:

```python
def upgrade():
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
```

### Troubleshooting

#### 1. Clean slate (development only)

```bash
# Remove all migration files !CAREFUL!
rm migration/versions/*.py

# Drop alembic_version table
psql -c "DROP TABLE IF EXISTS alembic_version;"

# Create fresh migration
alembic revision --autogenerate -m "initial migration"
alembic upgrade head
```

#### 2. Fix import issues

```ini
# Ensure all models are imported in env.py
# Check Python path in alembic.ini:
prepend_sys_path = .
```

#### 3. Database connection issues

```bash
# Test connection
psql $DATABASE_URL -c "SELECT 1;"

# Check environment variables
echo $DATABASE_URL
```

### Production Deployment

```bash
# 1. Backup database
pg_dump $DATABASE_URL > backup.sql

# 2. Apply migrations
alembic upgrade head

# 3. Verify migration
alembic current
```
