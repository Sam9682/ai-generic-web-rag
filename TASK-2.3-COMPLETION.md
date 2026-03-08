# Task 2.3 Completion: Database Connection Management and Session Handling

## Overview

Implemented comprehensive SQLAlchemy-based database connection management with connection pooling, session handling, context managers for transactions, and health check functions.

## Implementation Details

### File: `services/shared/database.py`

Replaced the basic psycopg2 connection pooling with a full-featured SQLAlchemy-based solution that provides:

#### 1. DatabaseManager Class

The main class for managing database connections with the following features:

**Configuration Options:**
- `pool_size`: Number of connections to maintain in the pool (default: 10)
- `max_overflow`: Maximum connections beyond pool_size (default: 20)
- `pool_timeout`: Seconds to wait for a connection (default: 30)
- `pool_recycle`: Seconds after which to recycle connections (default: 3600)
- `pool_pre_ping`: Enable connection health checks before using (default: True)

**Key Methods:**

1. **`initialize()`**: Creates the SQLAlchemy engine with connection pooling
   - Configures QueuePool for connection management
   - Sets up event listeners for logging
   - Creates session factory for generating database sessions

2. **`close()`**: Disposes of the engine and closes all connections
   - Should be called during application shutdown

3. **`create_session()`**: Creates a new database session
   - Returns a SQLAlchemy Session instance
   - Manual transaction management required

4. **`session_scope()`**: Context manager for automatic transaction handling
   - Automatically commits on success
   - Automatically rolls back on exception
   - Always closes the session
   - **This is the recommended way to use database sessions**

5. **`health_check(timeout=5)`**: Verifies database connectivity
   - Executes a simple SELECT 1 query
   - Returns True if database is healthy, False otherwise
   - Useful for monitoring and readiness checks

6. **`wait_for_db(max_retries=30, retry_interval=2, timeout=5)`**: Waits for database to become available
   - **Validates Requirement 16.2**: Wait for PostgreSQL health checks before initializing services
   - Repeatedly attempts to connect until successful or max retries reached
   - Returns True if database becomes available, False otherwise
   - Essential for service startup when PostgreSQL may not be ready yet

7. **`execute_raw_sql(sql, params)`**: Executes raw SQL queries
   - Useful for operations that don't fit well into ORM patterns
   - Returns results as list of dictionaries

#### 2. Convenience Functions

**`get_db_manager()`**: Returns singleton DatabaseManager instance
- Ensures only one database manager exists per application

**`init_db(wait_for_ready=True)`**: Initializes database with health check
- Creates database manager
- Waits for database to become available (if wait_for_ready=True)
- Initializes the connection pool
- **Recommended for service startup code**

**`get_session()`**: Context manager for getting a session
- Convenience wrapper around `get_db_manager().session_scope()`
- Simplifies imports and usage

## Usage Examples

### Basic Usage with Session Scope (Recommended)

```python
from services.shared.database import get_session
from services.shared.orm_models import Document

# Automatic transaction management
with get_session() as session:
    document = Document(
        title="My Document",
        content="Document content",
        file_path="/docs/my-doc.md"
    )
    session.add(document)
    # Automatically commits on exit
```

### Service Initialization

```python
from services.shared.database import init_db

# In service startup code
try:
    db_manager = init_db(wait_for_ready=True)
    print("Database is ready!")
except RuntimeError as e:
    print(f"Database failed to become available: {e}")
    sys.exit(1)
```

### Manual Session Management

```python
from services.shared.database import get_db_manager

db_manager = get_db_manager()
db_manager.initialize()

session = db_manager.create_session()
try:
    # Use session
    documents = session.query(Document).all()
    session.commit()
except Exception as e:
    session.rollback()
    raise
finally:
    session.close()
```

### Health Check

```python
from services.shared.database import get_db_manager

db_manager = get_db_manager()
db_manager.initialize()

if db_manager.health_check():
    print("Database is healthy")
else:
    print("Database is not responding")
```

### Raw SQL Execution

```python
from services.shared.database import get_db_manager

db_manager = get_db_manager()
db_manager.initialize()

results = db_manager.execute_raw_sql(
    "SELECT * FROM documents WHERE title = :title",
    {"title": "My Document"}
)
```

## Key Features

### 1. Connection Pool Configuration
- Uses SQLAlchemy's QueuePool for efficient connection management
- Configurable pool size and overflow
- Automatic connection recycling to prevent stale connections
- Pre-ping health checks before using connections

### 2. Context Managers for Transactions
- `session_scope()` provides automatic transaction management
- Commits on success, rolls back on exception
- Always closes sessions to prevent leaks
- Proper error handling and logging

### 3. Health Check Functions
- `health_check()` verifies database connectivity
- `wait_for_db()` waits for database to become available
- **Validates Requirement 16.2**: Services wait for PostgreSQL before initialization
- Configurable retry logic with exponential backoff support

### 4. Proper Error Handling
- Catches and logs OperationalError for connection issues
- Catches and logs SQLAlchemyError for database errors
- Automatic rollback on transaction failures
- Graceful handling of uninitialized state

### 5. Event Listeners
- Logs when new connections are created
- Logs when connections are checked out from pool
- Helps with debugging and monitoring

## Integration with ORM Models

The database manager works seamlessly with the ORM models defined in `services/shared/orm_models.py`:

```python
from services.shared.database import get_session
from services.shared.orm_models import Document, TextChunk

with get_session() as session:
    # Query documents
    documents = session.query(Document).filter_by(
        ingestion_status='completed'
    ).all()
    
    # Create new document
    doc = Document(
        title="New Doc",
        content="Content",
        file_path="/docs/new.md"
    )
    session.add(doc)
    
    # Query with relationships
    chunks = session.query(TextChunk).join(Document).filter(
        Document.title == "New Doc"
    ).all()
```

## Testing

Created two test files:

1. **`test_database_unit.py`**: Unit tests that don't require a database
   - Tests DatabaseManager creation and configuration
   - Tests error handling for uninitialized state
   - Tests singleton pattern
   - Can run without PostgreSQL

2. **`test_database.py`**: Integration tests that require a database
   - Tests actual database connectivity
   - Tests session creation and transactions
   - Tests health checks
   - Tests table creation
   - Requires PostgreSQL to be running

## Requirements Validation

✅ **Requirement 16.2**: When services start, THE System SHALL wait for PostgreSQL health checks before initializing dependent services

The `wait_for_db()` method implements this requirement by:
- Repeatedly attempting to connect to PostgreSQL
- Configurable retry count and interval
- Returns success/failure status
- Used in `init_db()` for service initialization

## Files Modified

1. **`services/shared/database.py`**: Complete rewrite with SQLAlchemy-based implementation
2. **`services/shared/__init__.py`**: Updated exports to include new DatabaseManager classes
3. **`services/shared/test_database_unit.py`**: Created unit tests
4. **`services/shared/test_database.py`**: Created integration tests

## Next Steps

The database connection management is now ready for use by other services:

1. **Document Ingestion Service** (Task 8): Can use `init_db()` to wait for database
2. **API Backend** (Task 14): Can use `get_session()` for request handling
3. **Vector Search Service** (Task 6): Can use `session_scope()` for queries
4. **Conversation Memory Service** (Task 10): Can use `session_scope()` for CRUD operations

## Notes

- The implementation uses SQLAlchemy 2.0 style with explicit session management
- Connection pooling is configured for production use with sensible defaults
- Health checks ensure services don't start before database is ready
- Context managers ensure proper transaction handling and resource cleanup
- All database operations should use `session_scope()` or `get_session()` for automatic transaction management
