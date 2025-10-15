# Handling Duplicate Customer Uploads

## ⚠️ Important: Duplicate Email Prevention

The system enforces a **UNIQUE constraint on customer email addresses**. This means:

- ✅ Each customer email can only exist **once** in the database
- ❌ Re-uploading the same file will fail with "Duplicate email" errors
- 🔒 This prevents accidental duplicate customer records

---

## 🔍 What Happens When You Upload the Same File Twice?

### First Upload:
```json
{
    "status": "completed",
    "total_records": 150,
    "successful_records": 150,
    "failed_records": 0
}
```

### Second Upload (Same File):
```json
{
    "status": "completed",
    "total_records": 150,
    "successful_records": 0,
    "failed_records": 150,
    "error_details": {
        "errors": [
            {
                "email": "bakerchristopher@example.org",
                "error": "Duplicate email or integrity constraint violation"
            },
            ...
        ],
        "total_errors": 150,
        "showing": 100
    }
}
```

**All 150 records fail** because those email addresses already exist in the database.

---

## ✅ Solutions & Best Practices

### Option 1: Clear Existing Data First (Testing)

If you want to test uploading the same file multiple times:

```bash
# Delete all customers (keeps users and batch history)
docker-compose exec -T postgres psql -U user -d customers_db -c "DELETE FROM customers;"

# Verify deletion
docker-compose exec -T postgres psql -U user -d customers_db -c "SELECT COUNT(*) FROM customers;"

# Now you can upload the same file again
curl -X POST "http://localhost:8000/upload?user_id=YOUR_USER_ID" \
  -F "file=@test_customers_150.csv"
```

### Option 2: Use Different Test Files

```bash
# First upload
curl -X POST "http://localhost:8000/upload?user_id=USER_ID" \
  -F "file=@test_customers_150.csv"

# Second upload (different file with different emails)
curl -X POST "http://localhost:8000/upload?user_id=USER_ID" \
  -F "file=@test_customers_200.csv"
```

### Option 3: Delete Specific User's Customers

```bash
# Delete only customers for a specific user
docker-compose exec -T postgres psql -U user -d customers_db -c \
  "DELETE FROM customers WHERE user_id = 'YOUR_USER_ID';"
```

### Option 4: Full Database Reset (Nuclear Option)

```bash
# Complete reset - deletes everything
docker-compose down -v
docker-compose up --build -d

# Recreate test users
docker-compose exec api python scripts/generate_users.py
```

---

## 🛠️ Production Recommendations

### For Real-World Use:

**1. Update Existing Customers (Upsert)**

Modify the task to UPDATE existing customers instead of failing:

```python
# In app/tasks.py, instead of just inserting:
existing_customer = db.query(Customer).filter(
    Customer.email == customer_data['email']
).first()

if existing_customer:
    # Update existing record
    for key, value in customer_data.items():
        setattr(existing_customer, key, value)
    db.commit()
else:
    # Insert new record
    customer = Customer(**customer_data)
    db.add(customer)
    db.commit()
```

**2. Provide Upload Modes**

Add an `upload_mode` parameter to the API:
- `create_only` - Fail on duplicates (current behavior)
- `update_only` - Only update existing customers
- `upsert` - Update if exists, create if new
- `skip_duplicates` - Silently skip duplicates

**3. Pre-Upload Validation**

Add an endpoint to validate files before uploading:
```bash
POST /validate-upload
- Returns: List of emails that already exist
- User can decide: proceed, skip duplicates, or cancel
```

---

## 📊 Check for Existing Emails Before Upload

**Query to check if emails exist:**

```bash
# Check if specific email exists
docker-compose exec -T postgres psql -U user -d customers_db -c \
  "SELECT email FROM customers WHERE email = 'bakerchristopher@example.org';"

# Count how many emails from your CSV already exist (manual check)
docker-compose exec -T postgres psql -U user -d customers_db -c \
  "SELECT COUNT(*) FROM customers WHERE email LIKE '%@example.org';"
```

---

## 🧪 Testing Workflow to Avoid Duplicates

### Clean Test Cycle:

```bash
# 1. Start fresh
docker-compose exec -T postgres psql -U user -d customers_db -c "DELETE FROM customers;"

# 2. Upload first file
curl -X POST "http://localhost:8000/upload?user_id=USER_ID" \
  -F "file=@test_customers_150.csv"

# 3. Check count
docker-compose exec -T postgres psql -U user -d customers_db -c \
  "SELECT COUNT(*) FROM customers;"
# Expected: 150

# 4. Clean again before next test
docker-compose exec -T postgres psql -U user -d customers_db -c "DELETE FROM customers;"

# 5. Upload different file
curl -X POST "http://localhost:8000/upload?user_id=USER_ID" \
  -F "file=@test_customers_200.csv"

# 6. Check count
docker-compose exec -T postgres psql -U user -d customers_db -c \
  "SELECT COUNT(*) FROM customers;"
# Expected: 200
```

---

## 🔍 Debugging Duplicate Issues

### Find Duplicate Emails in Database:

```sql
-- Check for any duplicate emails (shouldn't find any due to constraint)
SELECT email, COUNT(*) as count
FROM customers
GROUP BY email
HAVING COUNT(*) > 1;
```

### Check Email Distribution:

```sql
-- See which email domains are most common
SELECT 
    SUBSTRING(email FROM '@(.*)$') as domain,
    COUNT(*) as count
FROM customers
GROUP BY domain
ORDER BY count DESC
LIMIT 10;
```

### View Failed Batch Operations:

```bash
docker-compose exec -T postgres psql -U user -d customers_db -c \
  "SELECT id, file_name, successful_records, failed_records, 
          (error_details->'total_errors') as total_errors 
   FROM batch_operations 
   WHERE failed_records > 0 
   ORDER BY created_at DESC;"
```

---

## 💡 Quick Commands Reference

### Clear All Customers (Safe for Testing):
```bash
docker-compose exec -T postgres psql -U user -d customers_db -c "DELETE FROM customers;"
```

### Clear Specific User's Customers:
```bash
docker-compose exec -T postgres psql -U user -d customers_db -c \
  "DELETE FROM customers WHERE user_id = 'USER_ID_HERE';"
```

### Count Customers by User:
```bash
docker-compose exec -T postgres psql -U user -d customers_db -c \
  "SELECT u.email, COUNT(c.id) as customers 
   FROM users u 
   LEFT JOIN customers c ON u.id = c.user_id 
   GROUP BY u.email;"
```

### View Batch Operation Summary:
```bash
docker-compose exec -T postgres psql -U user -d customers_db -c \
  "SELECT file_name, status, successful_records, failed_records 
   FROM batch_operations 
   ORDER BY created_at DESC 
   LIMIT 10;"
```

---

## 📝 Summary

**The duplicate email error is NOT a bug - it's a feature!**

✅ **It prevents:**
- Duplicate customer records
- Data inconsistency
- Accidental re-imports

✅ **To test repeatedly:**
- Clear customers between uploads: `DELETE FROM customers;`
- Use different test files with unique emails
- Reset the entire database: `docker-compose down -v`

✅ **For production:**
- Implement upsert logic (update existing, insert new)
- Add pre-upload validation
- Provide user options for handling duplicates
- Show clear error messages in the UI

---

**Need to upload the same file for testing?**
```bash
# Just clear the customers table first
docker-compose exec -T postgres psql -U user -d customers_db -c "DELETE FROM customers;"

# Then upload again
curl -X POST "http://localhost:8000/upload?user_id=YOUR_USER_ID" \
  -F "file=@test_customers_150.csv"
```

Done! ✨
