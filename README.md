# Customer Batch Import System

A FastAPI-based application for batch importing customer data from CSV/Excel files with asynchronous processing using Celery.

## 🏗️ Architecture

- **FastAPI** - REST API framework
- **PostgreSQL** - Primary database
- **Redis** - Message broker for Celery
- **Celery** - Asynchronous task processing
- **SQLAlchemy** - ORM for database operations
- **Docker Compose** - Container orchestration

---

## 🚀 Quick Start

### 1. Start the System

```bash
# Start all services (API, PostgreSQL, Redis, Celery Worker, Flower)
docker-compose up --build -d

# Check if all services are running
docker-compose ps

# View logs
docker-compose logs -f api
docker-compose logs -f celery_worker
```

### 2. Generate Test Users

```bash
# Run inside the API container
docker-compose exec api python scripts/generate_users.py
```

This creates 3 test users:
- **admin@example.com** (ID will be displayed)
- **sarah@startup.com**
- **mike@business.com**

### 3. Access the Application

- **API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs (Interactive Swagger UI)
- **Celery Flower** (Task Monitoring): http://localhost:5555
- **Health Check**: http://localhost:8000/health

---

## 📚 API Endpoints

### 1. Root Endpoint

**GET** `/`

```bash
curl http://localhost:8000/
```

**Response:**
```json
{
  "message": "Customer Batch Upload API",
  "status": "running"
}
```

---

### 2. Health Check

**GET** `/health`

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy"
}
```

---

### 3. Upload Customer File

**POST** `/upload`

Upload a CSV or Excel file with customer data for batch processing.

**Parameters:**
- `user_id` (query parameter) - The ID of the user uploading the file
- `file` (form-data) - CSV or Excel file

**Supported File Formats:** `.csv`, `.xlsx`, `.xls`

**Required CSV Columns:**
- `first_name`
- `last_name`
- `email`

**Optional CSV Columns:**
- `phone` - Phone number (string)
- `source` - JSON array of source channels, e.g., `["website_contact_form", "google_ads"]`
- `address_line` - JSON array of address lines, e.g., `["123 Main St", "Apt 4B"]`
- `city` - City name (string)
- `state` - State/province (string)
- `country` - Country name (string)
- `postal_code` - Postal/ZIP code (string)
- `customer_metadata` - JSON object with custom fields, e.g., `{"lead_score": 85, "campaign_source": "summer_sale_2024"}`
- `notes` - Additional notes (string)

**CSV Format for JSON Fields:**

For fields that accept arrays or objects (source, address_line, customer_metadata), use JSON string format:

```csv
first_name,last_name,email,source,address_line,customer_metadata
John,Smith,john@example.com,"[""website"",""google_ads""]","[""123 Main St"",""Apt 4B""]","{""lead_score"":85,""campaign"":""summer_2024""}"
```

Or in your spreadsheet application, enter the JSON as text:
- `source`: `["website_contact_form", "google_ads"]`
- `address_line`: `["123 Main Street", "Apt 4B"]`
- `customer_metadata`: `{"lead_score": 85, "preferred_contact_method": "email"}`

**Example using cURL:**

```bash
# Replace USER_ID with actual user ID from generate_users.py output
curl -X POST "http://localhost:8000/upload?user_id=7605ba9e-e8b7-44b6-a377-9c4f48f3e5d5" \
  -F "file=@test_customers_150.csv"
```

**Example using HTTPie:**

```bash
http -f POST "http://localhost:8000/upload?user_id=7605ba9e-e8b7-44b6-a377-9c4f48f3e5d5" \
  file@test_customers_150.csv
```

**Response:**
```json
{
  "batch_id": "bffe6449-7d98-4004-a6e4-25d376519517",
  "status": "pending",
  "message": "File uploaded successfully. Processing in background."
}
```

**Testing with Different Files:**

```bash
# Test with 150 customers
curl -X POST "http://localhost:8000/upload?user_id=YOUR_USER_ID" \
  -F "file=@test_customers_150.csv"

# Test with 200 customers
curl -X POST "http://localhost:8000/upload?user_id=YOUR_USER_ID" \
  -F "file=@test_customers_200.csv"
```

---

### 4. Get Batch Status

**GET** `/batch/{batch_id}`

Check the status and progress of a batch upload operation.

**Example:**

```bash
# Replace BATCH_ID with the actual batch_id from upload response
curl http://localhost:8000/batch/bffe6449-7d98-4004-a6e4-25d376519517
```

**Example with Pretty Print:**

```bash
curl -s http://localhost:8000/batch/YOUR_BATCH_ID | python3 -m json.tool
```

**Response (Processing):**
```json
{
  "id": "bffe6449-7d98-4004-a6e4-25d376519517",
  "user_id": "7605ba9e-e8b7-44b6-a377-9c4f48f3e5d5",
  "operation_type": "customer_upload",
  "entity_type": "customer",
  "file_name": "test_customers_150.csv",
  "file_size": 19907,
  "status": "processing",
  "total_records": 150,
  "processed_records": 75,
  "successful_records": 75,
  "failed_records": 0,
  "error_details": null,
  "started_at": "2025-10-13T20:20:47.277349",
  "completed_at": null,
  "created_at": "2025-10-13T20:20:47.207049"
}
```

**Response (Completed):**
```json
{
  "id": "bffe6449-7d98-4004-a6e4-25d376519517",
  "user_id": "7605ba9e-e8b7-44b6-a377-9c4f48f3e5d5",
  "operation_type": "customer_upload",
  "entity_type": "customer",
  "file_name": "test_customers_150.csv",
  "file_size": 19907,
  "status": "completed",
  "total_records": 150,
  "processed_records": 150,
  "successful_records": 150,
  "failed_records": 0,
  "error_details": null,
  "started_at": "2025-10-13T20:20:47.277349",
  "completed_at": "2025-10-13T20:20:47.304440",
  "created_at": "2025-10-13T20:20:47.207049"
}
```

**Response (With Errors):**
```json
{
  "id": "...",
  "status": "completed",
  "total_records": 150,
  "processed_records": 150,
  "successful_records": 145,
  "failed_records": 5,
  "error_details": {
    "errors": [
      {
        "row": 23,
        "email": "invalid-email",
        "error": "Invalid email format"
      },
      {
        "email": "duplicate@example.com",
        "error": "Duplicate email or integrity constraint violation"
      }
    ],
    "total_errors": 5,
    "showing": 5
  }
}
```

---

## 🗄️ Database Access

### Connect to PostgreSQL

```bash
# Connect to PostgreSQL container
docker-compose exec postgres psql -U user -d customers_db
```

### Useful PostgreSQL Commands

Once inside the PostgreSQL shell:

```sql
-- List all tables
\dt

-- Describe table structure
\d users
\d customers
\d batch_operations

-- Exit
\q
```

---

## 📊 Database Queries

### View All Users

```bash
# One-liner from host
docker-compose exec postgres psql -U user -d customers_db -c "SELECT id, email, username, first_name, last_name, organization_name, is_active FROM users;"
```

**Or in psql shell:**
```sql
SELECT id, email, username, first_name, last_name, organization_name, is_active 
FROM users;
```

---

### View All Customers

```bash
# Count total customers
docker-compose exec postgres psql -U user -d customers_db -c "SELECT COUNT(*) FROM customers;"

# View first 10 customers
docker-compose exec postgres psql -U user -d customers_db -c "SELECT id, first_name, last_name, email, city, state FROM customers LIMIT 10;"
```

**Or in psql shell:**
```sql
-- Count customers per user
SELECT u.email, u.first_name, u.last_name, COUNT(c.id) as customer_count
FROM users u
LEFT JOIN customers c ON u.id = c.user_id
GROUP BY u.id, u.email, u.first_name, u.last_name;

-- View customers with details
SELECT 
    c.id,
    c.first_name,
    c.last_name,
    c.email,
    c.phone,
    c.city,
    c.state,
    c.country,
    u.email as owner_email
FROM customers c
JOIN users u ON c.user_id = u.id
LIMIT 20;
```

---

### View Batch Operations

```bash
# View all batch operations
docker-compose exec postgres psql -U user -d customers_db -c "SELECT id, file_name, status, total_records, successful_records, failed_records, created_at FROM batch_operations ORDER BY created_at DESC;"
```

**Or in psql shell:**
```sql
-- View batch operations with user info
SELECT 
    bo.id,
    u.email as user_email,
    bo.file_name,
    bo.status,
    bo.total_records,
    bo.processed_records,
    bo.successful_records,
    bo.failed_records,
    bo.created_at,
    bo.completed_at
FROM batch_operations bo
JOIN users u ON bo.user_id = u.id
ORDER BY bo.created_at DESC;

-- View failed batch operations
SELECT 
    id,
    file_name,
    status,
    error_details,
    created_at
FROM batch_operations
WHERE status = 'failed'
ORDER BY created_at DESC;
```

---

### Advanced Queries

```sql
-- Find customers by email domain
SELECT email, first_name, last_name, city
FROM customers
WHERE email LIKE '%@gmail.com'
LIMIT 10;

-- Find duplicate emails (if any)
SELECT email, COUNT(*) as count
FROM customers
GROUP BY email
HAVING COUNT(*) > 1;

-- View customers created in last hour
SELECT id, first_name, last_name, email, created_at
FROM customers
WHERE created_at >= NOW() - INTERVAL '1 hour'
ORDER BY created_at DESC;

-- Batch operation statistics
SELECT 
    status,
    COUNT(*) as count,
    SUM(total_records) as total_records,
    SUM(successful_records) as successful_records,
    SUM(failed_records) as failed_records
FROM batch_operations
GROUP BY status;
```

---

## 🔍 Monitoring & Debugging

### View Application Logs

```bash
# View API logs
docker-compose logs -f api

# View Celery worker logs
docker-compose logs -f celery_worker

# View PostgreSQL logs
docker-compose logs -f postgres

# View Redis logs
docker-compose logs -f redis

# View all logs
docker-compose logs -f
```

### Monitor Celery Tasks

Visit **Flower** at http://localhost:5555

- View active tasks
- See task history
- Monitor worker status
- View task execution times

### Check Container Status

```bash
# List all containers
docker-compose ps

# Check resource usage
docker stats

# Restart a specific service
docker-compose restart api
docker-compose restart celery_worker

# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v
```

---

## 🧪 Complete Testing Workflow

### Step 1: Start System
```bash
docker-compose up --build -d
```

### Step 2: Generate Test Users
```bash
docker-compose exec api python scripts/generate_users.py
```

**Copy the first user ID from output (e.g., `7605ba9e-e8b7-44b6-a377-9c4f48f3e5d5`)**

### Step 3: Verify Database is Empty
```bash
docker-compose exec postgres psql -U user -d customers_db -c "SELECT COUNT(*) FROM customers;"
```

**Expected:** `count | 0`

### Step 4: Upload Test File
```bash
curl -X POST "http://localhost:8000/upload?user_id=7605ba9e-e8b7-44b6-a377-9c4f48f3e5d5" \
  -F "file=@test_customers_150.csv"
```

**Copy the `batch_id` from response**

### Step 5: Check Batch Status
```bash
# Wait a few seconds, then check status
sleep 3
curl -s http://localhost:8000/batch/YOUR_BATCH_ID | python3 -m json.tool
```

### Step 6: Verify Customers in Database
```bash
docker-compose exec postgres psql -U user -d customers_db -c "SELECT COUNT(*) FROM customers;"
```

**Expected:** `count | 150`

### Step 7: View Sample Customers
```bash
docker-compose exec postgres psql -U user -d customers_db -c "SELECT first_name, last_name, email, city FROM customers LIMIT 5;"
```

### Step 8: Check Batch Operations
```bash
docker-compose exec postgres psql -U user -d customers_db -c "SELECT id, file_name, status, successful_records, failed_records FROM batch_operations;"
```

---

## 🎯 Interactive Testing with Swagger UI

1. Open http://localhost:8000/docs in your browser
2. You'll see all available endpoints with **Try it out** buttons
3. Test each endpoint interactively:
   - **POST /upload**: Click "Try it out", enter `user_id`, select file, click "Execute"
   - **GET /batch/{batch_id}**: Enter the batch_id, click "Execute"
   - View request/response in real-time

---

## 📁 Project Structure

```
batch_import_unisense/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application & endpoints
│   ├── models.py            # SQLAlchemy models (User, Customer, BatchOperation)
│   ├── schemas.py           # Pydantic schemas for API validation
│   ├── database.py          # Database connection & session management
│   ├── celery_app.py        # Celery configuration
│   └── tasks.py             # Celery tasks (process_customer_upload)
├── scripts/
│   ├── generate_users.py    # Generate test users
│   └── generate_csv.py      # Generate test CSV files
├── uploads/                 # Temporary upload directory
├── test_customers_150.csv   # Test file with 150 customers
├── test_customers_200.csv   # Test file with 200 customers
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker image configuration
├── docker-compose.yml      # Multi-container orchestration
└── README.md              # This file
```

---

## 🛠️ Database Schema

### Users Table
```sql
CREATE TABLE users (
    id VARCHAR PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    username VARCHAR UNIQUE NOT NULL,
    first_name VARCHAR,
    last_name VARCHAR,
    profile_image_url VARCHAR,
    phone_number VARCHAR,
    organization_name VARCHAR,
    role VARCHAR DEFAULT 'admin',
    is_active BOOLEAN DEFAULT TRUE,
    email_verified BOOLEAN DEFAULT FALSE,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    last_login_at TIMESTAMP,
    user_metadata JSON
);
```

### Customers Table
```sql
CREATE TABLE customers (
    id VARCHAR PRIMARY KEY,
    first_name VARCHAR,
    last_name VARCHAR,
    email VARCHAR UNIQUE NOT NULL,
    phone VARCHAR,
    source JSON,
    address_line JSON,
    city VARCHAR,
    state VARCHAR,
    country VARCHAR,
    postal_code VARCHAR,
    customer_metadata JSON,
    notes TEXT,
    total_conversations INTEGER DEFAULT 0,
    first_contact_at TIMESTAMP,
    last_contact_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    user_id VARCHAR REFERENCES users(id) NOT NULL
);
```

### Batch Operations Table
```sql
CREATE TABLE batch_operations (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR REFERENCES users(id) NOT NULL,
    operation_type VARCHAR DEFAULT 'customer_upload',
    entity_type VARCHAR DEFAULT 'customer',
    file_name VARCHAR NOT NULL,
    file_url VARCHAR,
    file_size BIGINT,
    status VARCHAR DEFAULT 'pending',
    total_records INTEGER DEFAULT 0,
    processed_records INTEGER DEFAULT 0,
    successful_records INTEGER DEFAULT 0,
    failed_records INTEGER DEFAULT 0,
    error_details JSON,
    result_data JSON,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

---

## 🔧 Environment Variables

Default values are set in `docker-compose.yml`. To customize, create a `.env` file:

```env
# Database
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/customers_db

# Redis
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0

# API
API_PORT=8000
```

---

## 🐛 Troubleshooting

### Issue: "Connection refused" errors

```bash
# Check if all containers are running
docker-compose ps

# Restart services
docker-compose restart
```

### Issue: Database connection errors

```bash
# Check PostgreSQL logs
docker-compose logs postgres

# Recreate database
docker-compose down -v
docker-compose up --build -d
docker-compose exec api python scripts/generate_users.py
```

### Issue: Celery tasks not processing

```bash
# Check Celery worker logs
docker-compose logs celery_worker

# Check Redis connection
docker-compose exec redis redis-cli ping
# Should return: PONG

# Restart Celery worker
docker-compose restart celery_worker
```

### Issue: Import errors in Python

```bash
# Rebuild containers to update dependencies
docker-compose up --build -d
```

---

## 📝 Notes

- **File Size Limit**: 50MB per upload
- **Batch Size**: Processes 1000 records at a time
- **Error Handling**: First 100 errors are stored per batch
- **Duplicate Emails**: ⚠️ Email addresses must be unique - re-uploading the same file will fail with duplicate email errors (see `HANDLING_DUPLICATES.md`)
- **Auto-cleanup**: Uploaded files are deleted after processing

### ⚠️ Important: Re-uploading Files

If you upload the same CSV file twice, all records will fail with "Duplicate email" errors because the database enforces unique email addresses. This is by design to prevent duplicate customer records.

**For testing:** Clear customers before re-uploading:
```bash
docker-compose exec -T postgres psql -U user -d customers_db -c "DELETE FROM customers;"
```

See `HANDLING_DUPLICATES.md` for detailed information and solutions.

---

## 🎉 Success Criteria

Your system is working correctly if:

1. ✅ All containers start without errors: `docker-compose ps` shows all as "Up"
2. ✅ API responds: `curl http://localhost:8000/health` returns `{"status":"healthy"}`
3. ✅ File upload returns `batch_id` and status `"pending"`
4. ✅ Batch status changes from `"pending"` → `"processing"` → `"completed"`
5. ✅ Customers appear in database: `SELECT COUNT(*) FROM customers` matches uploaded records
6. ✅ Celery worker logs show task completion: `succeeded in X.XXs`

---

## 📧 Contact & Support

For issues or questions:
1. Check logs: `docker-compose logs -f`
2. Review Swagger UI: http://localhost:8000/docs
3. Monitor tasks: http://localhost:5555

---

**Happy Testing! 🚀**
