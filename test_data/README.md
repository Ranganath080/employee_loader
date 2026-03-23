# Test Data Directory

This directory contains sample employee data for testing the ETL pipeline.

## Available Test Files

### 1. employees_sample.csv
- Format: Comma-separated values
- Records: 5 sample employees
- Status: ✓ Ready to use

### 2. employees_sample.json
- Format: JSON (array of objects)
- Records: 5 sample employees
- Status: ✓ Ready to use

### 3. employees_sample.xml
- Format: XML (structured hierarchical format)
- Records: 5 sample employees
- Status: ✓ Ready to use

### 4. employees_sample.parquet
- Format: Apache Parquet (columnar binary format)
- Records: 5 sample employees
- Status: ⚠ Generate using the script below

## Generating Parquet Test Data

Run the generation script from the project root:

```bash
python generate_test_data.py
```

This will:
1. Read the JSON employee data
2. Convert date columns to proper datetime format
3. Write to Apache Parquet format

## Sample Data Schema

All test files contain the same 5 employee records with these fields:

| Field | Type | Example |
|-------|------|---------|
| id | INT | 1 |
| aadhar | BIGINT | 123456789012 |
| age | SMALLINT | 28 |
| salary | NUMERIC(10,2) | 45000.00 |
| gender | CHAR(1) | M |
| firstname | VARCHAR(255) | John |
| lastname | VARCHAR(255) | Smith |
| address | TEXT | 123 Main St, New York, NY 10001 |
| dob | DATE | 1995-05-15 |
| doj | DATE | 2020-01-10 |
| active | BOOLEAN | true |

## Testing the ETL Pipeline

Extract from CSV:
```bash
python src/main.py --input-location ./test_data --file-type csv
```

Extract from JSON:
```bash
python src/main.py --input-location ./test_data --file-type json
```

Extract from XML:
```bash
python src/main.py --input-location ./test_data --file-type xml
```

Extract from Parquet:
```bash
python src/main.py --input-location ./test_data --file-type parquet
```

Load to database:
```bash
python src/main.py \
  --input-location ./test_data \
  --file-type csv \
  --db-host localhost \
  --db-port 5432 \
  --db-user admin \
  --db-password password \
  --db-name employee_db \
  --db-table employee
```
