# Quick Reference - Customer Batch Import System

## 🚀 Essential Commands

### Start/Stop System
```bash
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# Rebuild and start
docker-compose up --build -d

# View logs
docker-compose logs -f api
docker-compose logs -f celery_worker
```

---

## 🧪 Testing Quick Commands

### 1. Generate Test Users
```bash
docker-compose exec api python scripts/generate_users.py
```
**Copy the user ID from output!**

### 2. Upload File (Replace USER_ID)
```bash
# Small file (150 records)
curl -X POST "http://localhost:8000/upload?user_id=USER_ID" \
  -F "file=@test_customers_150.csv"

# Large file (200 records)
curl -X POST "http://localhost:8000/upload?user_id=USER_ID" \
  -F "file=@test_customers_200.csv"
```
**Copy the batch_id from response!**

### 3. Check Status (Replace BATCH_ID)
```bash
curl -s http://localhost:8000/batch/BATCH_ID | python3 -m json.tool
```

---

## 🗄️ Database Quick Checks

### Connect to PostgreSQL
```bash
docker-compose exec postgres psql -U user -d customers_db
```

### Quick Queries (One-liners)

**Count Users:**
```bash
docker-compose exec postgres psql -U user -d customers_db -c "SELECT COUNT(*) FROM users;"
```

**Count Customers:**
```bash
docker-compose exec postgres psql -U user -d customers_db -c "SELECT COUNT(*) FROM customers;"
```

**View All Users:**
```bash
docker-compose exec postgres psql -U user -d customers_db -c "SELECT email, first_name, last_name, organization_name FROM users;"
```

**View Recent Customers:**
```bash
docker-compose exec postgres psql -U user -d customers_db -c "SELECT first_name, last_name, email, city, state FROM customers LIMIT 10;"
```

**View Batch Operations:**
```bash
docker-compose exec postgres psql -U user -d customers_db -c "SELECT file_name, status, total_records, successful_records, failed_records FROM batch_operations ORDER BY created_at DESC LIMIT 5;"
```

**Customers per User:**
```bash
docker-compose exec postgres psql -U user -d customers_db -c "SELECT u.email, COUNT(c.id) as customer_count FROM users u LEFT JOIN customers c ON u.id = c.user_id GROUP BY u.email;"
```

---

## 📍 Access Points

| Service | URL |
|---------|-----|
| API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| Health Check | http://localhost:8000/health |
| Celery Flower | http://localhost:5555 |

---

## 🧹 Cleanup Commands

```bash
# Clear customers only (for re-testing same file)
docker-compose exec -T postgres psql -U user -d customers_db -c "DELETE FROM customers;"

# Remove all containers but keep data
docker-compose down

# Remove everything including data (⚠️ DESTRUCTIVE)
docker-compose down -v

# Remove uploaded files
rm -rf uploads/*

# Clear Docker cache
docker system prune -a
```

### ⚠️ Note on Duplicate Uploads
**If you upload the same file twice, all records will fail** due to duplicate email addresses. This is expected behavior - emails must be unique.

To test the same file again:
```bash
docker-compose exec -T postgres psql -U user -d customers_db -c "DELETE FROM customers;"
```

---

## 📊 Monitoring

### Check Container Status
```bash
docker-compose ps
```

### View Resource Usage
```bash
docker stats
```

### Tail All Logs
```bash
docker-compose logs -f
```

---

## 🐛 Quick Fixes

### Restart API
```bash
docker-compose restart api
```

### Restart Celery Worker
```bash
docker-compose restart celery_worker
```

### Full Reset
```bash
docker-compose down -v
docker-compose up --build -d
docker-compose exec api python scripts/generate_users.py
```

---

## 📝 Example Full Test Flow

```bash
# 1. Start system
docker-compose up -d

# 2. Generate users and copy first user ID
docker-compose exec api python scripts/generate_users.py

# 3. Upload file (replace USER_ID)
curl -X POST "http://localhost:8000/upload?user_id=7605ba9e-e8b7-44b6-a377-9c4f48f3e5d5" \
  -F "file=@test_customers_150.csv"

# 4. Wait 3 seconds
sleep 3

# 5. Check status (replace BATCH_ID)
curl -s http://localhost:8000/batch/bffe6449-7d98-4004-a6e4-25d376519517 | python3 -m json.tool

# 6. Verify in database
docker-compose exec postgres psql -U user -d customers_db -c "SELECT COUNT(*) FROM customers;"
```

---

## 🎯 PostgreSQL Cheat Sheet

**Inside psql shell** (`docker-compose exec postgres psql -U user -d customers_db`):

```sql
-- List tables
\dt

-- Describe table
\d users
\d customers
\d batch_operations

-- Count records
SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM batch_operations;

-- Exit
\q
```

---

## ✅ Health Check Commands

```bash
# API health
curl http://localhost:8000/health

# Redis health
docker-compose exec redis redis-cli ping

# PostgreSQL health
docker-compose exec postgres pg_isready -U postgres

# Check all containers
docker-compose ps | grep Up
```
