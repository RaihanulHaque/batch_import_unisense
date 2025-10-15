# CSV Format Guide - Customer Import

## 📋 CSV Structure

### Required Columns
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `first_name` | String | Customer's first name | `John` |
| `last_name` | String | Customer's last name | `Smith` |
| `email` | Email | Unique email address | `john.smith@example.com` |

### Optional Columns
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `phone` | String | Phone number | `+1-555-012-3456` |
| `source` | JSON Array | Lead source channels | `["website_contact_form", "google_ads"]` |
| `address_line` | JSON Array | Address lines | `["123 Main St", "Apt 4B"]` |
| `city` | String | City name | `New York` |
| `state` | String | State/Province | `NY` |
| `country` | String | Country name | `USA` |
| `postal_code` | String | Postal/ZIP code | `10001` |
| `customer_metadata` | JSON Object | Custom metadata fields | `{"lead_score": 85}` |
| `notes` | String | Additional notes | `Interested in enterprise plan` |

---

## 🔧 JSON Fields in CSV

Three columns accept JSON data: `source`, `address_line`, and `customer_metadata`.

### How to Format JSON in CSV

#### Method 1: Double Quotes (Recommended for CSV editors)
```csv
"[""website"", ""google_ads""]"
```

#### Method 2: Single Quotes (Convert to double quotes in CSV)
```csv
"['website', 'google_ads']"
```

#### Method 3: Direct JSON (Works in Excel/Google Sheets)
Just type the JSON directly in the cell:
```
["website", "google_ads"]
```

---

## 📝 Field Details

### 1. source (JSON Array)

**Purpose:** Track where the customer came from (multiple sources possible)

**Common Values:**
- `website_contact_form`
- `google_ads`
- `facebook_ads`
- `linkedin`
- `referral`
- `cold_call`
- `email_campaign`
- `trade_show`
- `organic_search`
- `twitter`
- `instagram`
- `webinar`

**Examples:**
```json
["website_contact_form", "google_ads"]
["linkedin"]
["referral", "trade_show", "email_campaign"]
```

**CSV Format:**
```csv
source
"[""website_contact_form"", ""google_ads""]"
"[""linkedin""]"
"[""referral"", ""trade_show""]"
```

---

### 2. address_line (JSON Array)

**Purpose:** Store multi-line addresses (street, apartment, etc.)

**Examples:**
```json
["123 Main Street", "Apt 4B"]
["456 Oak Avenue"]
["789 Business Park", "Building C", "Floor 3"]
```

**CSV Format:**
```csv
address_line
"[""123 Main Street"", ""Apt 4B""]"
"[""456 Oak Avenue""]"
"[""789 Business Park"", ""Building C"", ""Floor 3""]"
```

---

### 3. customer_metadata (JSON Object)

**Purpose:** Store custom fields and data specific to your business needs

**Common Fields:**
- `lead_score` (integer): 0-100 score for lead quality
- `preferred_contact_method` (string): email, phone, sms, video_call
- `last_visited_page` (string): Last page visited on website
- `campaign_source` (string): Marketing campaign identifier
- `industry` (string): Customer's industry
- `company_size` (string): Company size category
- `budget_range` (string): Expected budget

**Example:**
```json
{
  "lead_score": 85,
  "preferred_contact_method": "email",
  "last_visited_page": "/pricing",
  "campaign_source": "summer_sale_2024",
  "industry": "Technology",
  "company_size": "51-200",
  "budget_range": "$5K-$10K"
}
```

**CSV Format:**
```csv
customer_metadata
"{""lead_score"": 85, ""preferred_contact_method"": ""email"", ""last_visited_page"": ""/pricing""}"
```

---

## 📄 Complete CSV Example

### Simple Example (Minimal Fields)
```csv
first_name,last_name,email,phone,city,state,country
John,Smith,john.smith@example.com,+1-555-012-3456,New York,NY,USA
Sarah,Johnson,sarah.johnson@example.com,+1-555-987-6543,Los Angeles,CA,USA
```

### Advanced Example (With JSON Fields)
```csv
first_name,last_name,email,phone,source,address_line,city,state,country,postal_code,customer_metadata,notes
John,Smith,john.smith@example.com,+1-555-012-3456,"[""website_contact_form"", ""google_ads""]","[""123 Main Street"", ""Apt 4B""]",New York,NY,USA,10001,"{""lead_score"": 85, ""preferred_contact_method"": ""email"", ""last_visited_page"": ""/pricing"", ""campaign_source"": ""summer_sale_2024""}",Interested in enterprise plan
Sarah,Johnson,sarah.johnson@example.com,+1-555-987-6543,"[""linkedin"", ""referral""]","[""456 Oak Avenue""]",Los Angeles,CA,USA,90001,"{""lead_score"": 92, ""preferred_contact_method"": ""phone"", ""campaign_source"": ""spring_launch_2025""}",Very interested
```

---

## 🛠️ Creating CSV Files

### Using Excel/Google Sheets

1. **Create columns** with the exact headers (case-sensitive)
2. **Enter data** in each row
3. **For JSON fields**, type directly in cell:
   - `source`: `["website", "google_ads"]`
   - `address_line`: `["123 Main St", "Apt 4B"]`
   - `customer_metadata`: `{"lead_score": 85, "campaign": "summer_2024"}`
4. **Export as CSV**: File → Save As → CSV

### Using Text Editor

Save with `.csv` extension and use proper escaping:
```csv
first_name,last_name,email,source
John,Smith,john@example.com,"[""website"", ""ads""]"
```

### Using Python

```python
import csv
import json

with open('customers.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['first_name', 'last_name', 'email', 'source', 'customer_metadata'])
    writer.writeheader()
    writer.writerow({
        'first_name': 'John',
        'last_name': 'Smith',
        'email': 'john@example.com',
        'source': json.dumps(['website', 'google_ads']),
        'customer_metadata': json.dumps({'lead_score': 85, 'campaign': 'summer_2024'})
    })
```

---

## ✅ Validation Rules

### Email
- Must be unique (no duplicates allowed)
- Must be valid email format: `user@domain.com`
- Automatically converted to lowercase

### Phone
- Any format accepted: `+1-555-123-4567`, `(555) 123-4567`, `5551234567`
- Stored as-is (no auto-formatting)

### JSON Fields
- **Valid JSON required** for `source`, `address_line`, `customer_metadata`
- If JSON is invalid, attempts fallback:
  - `source`: Treats as single source array
  - `address_line`: Treats as single address line
  - `customer_metadata`: Stores as `{"raw_value": "..."}`

### Empty/Null Values
- Empty strings `""` are treated as NULL
- Optional fields can be omitted entirely
- Required fields must have values

---

## 🧪 Testing Your CSV

### 1. Use the Sample File
```bash
# Download sample
curl -o sample.csv https://your-server/sample_customers.csv

# Upload sample
curl -X POST "http://localhost:8000/upload?user_id=YOUR_USER_ID" \
  -F "file=@sample.csv"
```

### 2. Generate Test Data
```bash
# Inside Docker container
docker-compose exec api python scripts/generate_csv.py

# This creates:
# - test_customers_150.csv (150 customers with full JSON fields)
# - test_customers_200.csv (200 customers with full JSON fields)
```

### 3. Validate Before Upload
Check your CSV has:
- ✅ Correct column headers (case-sensitive)
- ✅ Required fields: first_name, last_name, email
- ✅ Valid JSON in source/address_line/customer_metadata columns
- ✅ Unique email addresses
- ✅ No special characters breaking CSV format

---

## 🐛 Common Issues & Solutions

### Issue: "Invalid email format"
**Problem:** Email doesn't match `user@domain.com` pattern  
**Solution:** Ensure email has `@` and valid domain

### Issue: "Duplicate email"
**Problem:** Email already exists in database  
**Solution:** Use unique emails or clear database first

### Issue: JSON parsing fails
**Problem:** Invalid JSON in source/address_line/customer_metadata  
**Solution:** 
- Use proper JSON format: `["value1", "value2"]` or `{"key": "value"}`
- Escape quotes in CSV: `"[""value""]"`
- Or use CSV generation script to auto-format

### Issue: "Missing required columns"
**Problem:** CSV doesn't have first_name, last_name, or email columns  
**Solution:** Add missing columns with exact names (case-sensitive)

### Issue: Special characters breaking CSV
**Problem:** Quotes, commas, newlines in data  
**Solution:** 
- Wrap fields in quotes: `"John, Jr."`
- Escape internal quotes: `"He said ""hello"""`
- Or use CSV library/tool for proper escaping

---

## 📊 Sample Data

See `sample_customers.csv` for a working example with all field types.

**Quick Test:**
```bash
# Upload the sample file
curl -X POST "http://localhost:8000/upload?user_id=YOUR_USER_ID" \
  -F "file=@sample_customers.csv"

# Check status
curl http://localhost:8000/batch/BATCH_ID | python3 -m json.tool

# View imported data
docker-compose exec -T postgres psql -U user -d customers_db -c \
  "SELECT first_name, last_name, email, source, customer_metadata FROM customers LIMIT 5;"
```

---

## 💡 Best Practices

1. **Test with small file first** (5-10 records) before bulk import
2. **Validate JSON** fields before creating CSV
3. **Use consistent formats** for phone, dates, etc.
4. **Keep backups** of your CSV files
5. **Check for duplicates** in your source data first
6. **Use meaningful metadata** fields for your business needs
7. **Document** your custom metadata schema

---

## 📚 Resources

- Sample CSV: `sample_customers.csv`
- Generate test data: `python scripts/generate_csv.py`
- API Documentation: http://localhost:8000/docs
- Duplicate handling: See `HANDLING_DUPLICATES.md`

---

**Need help?** Check the error details in the batch status response for specific validation failures.
