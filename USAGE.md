# Employee Loader - Usage Examples

## Requirements

Install dependencies from requirements.txt:
```bash
pip install -r requirements.txt
```

**Required packages:**
- `pandas>=1.3.0` — Data manipulation framework
- `pyodbc>=4.0.32` — PostgreSQL database connectivity
- `lxml>=4.9.0` — XML file support
- `pyarrow>=10.0.0` — Parquet file support

## Setup: Create Employee Table in PostgreSQL

Before loading data, create the employee table:

```sql
CREATE TABLE employee (
    id INT PRIMARY KEY,
    aadhar BIGINT,
    age SMALLINT,
    salary NUMERIC(10,2),
    gender CHAR(1),
    firstname VARCHAR(255),
    lastname VARCHAR(255),
    address TEXT,
    dob DATE,
    doj DATE,
    active BOOLEAN
);
```

## Basic File Extraction Only
Extract CSV files from a network location:
```bash
python src/main.py --input-location ".\test_data" --file-type csv
```

## Extract and Save to Output Location
Extract CSV files and save them to an output directory:
```bash
python src/main.py \
  --input-location ".\test_data" \
  --output-location ".\output" \
  --file-type csv
```

## Load Employee Data to PostgreSQL Database

### Basic insert into employee table:
```bash
python src/main.py \
  --input-location ".\test_data" \
  --file-type csv \
  --db-host localhost \
  --db-port 5432 \
  --db-user admin \
  --db-password your_password \
  --db-name employee_db \
  --db-table employee
```

### With sample employee data included:
```bash
python src/main.py \
  --input-location ".\test_data" \
  --file-type csv \
  --db-host localhost \
  --db-port 5432 \
  --db-user admin \
  --db-password your_password \
  --db-name employee_db \
  --db-table employee
```

This will load the sample data from `test_data/employees_sample.csv` into the employee table.

## Extract, Save, AND Load to Employee Database
Combine all operations:
```bash
python src/main.py \
  --input-location "C:\employee_data" \
  --output-location "C:\employee_output" \
  --file-type csv \
  --db-host localhost \
  --db-port 5432 \
  --db-user admin \
  --db-password your_password \
  --db-name employee_db \
  --db-table employee
```

## CSV Column Mapping to Employee Table

The loader automatically maps CSV columns (case-insensitive) to the employee table:

| Employee Table Column | CSV Column Name | Data Type | Notes |
|---|---|---|---|
| id | id | INT | Primary Key |
| aadhar | aadhar | BIGINT | 12-digit Aadhaar number |
| age | age | SMALLINT | Employee age |
| salary | salary | NUMERIC(10,2) | Salary with 2 decimal places |
| gender | gender | CHAR(1) | Single character (M/F) |
| firstname | firstname | VARCHAR(255) | First name |
| lastname | lastname | VARCHAR(255) | Last name |
| address | address | TEXT | Full address |
| dob | dob | DATE | Date of birth (YYYY-MM-DD) |
| doj | doj | DATE | Date of joining (YYYY-MM-DD) |
| active | active | BOOLEAN | true/false or 0/1 |

## Supported File Formats
- **CSV** (.csv)
- **JSON** (.json)
- **XML** (.xml)
- **Parquet** (.parquet)

## Database Options
- **--db-host**: PostgreSQL server host (required for DB loading)
- **--db-port**: PostgreSQL server port (default: 5432)
- **--db-user**: Database user (required for DB loading)
- **--db-password**: Database password (required for DB loading)
- **--db-name**: Database name (required for DB loading)
- **--db-table**: Target table name (must be 'employee' for employee data)

## Notes
- Database loading uses **pyodbc** for PostgreSQL connections
- The table must already exist before loading data
- Data types are automatically converted based on column names:
  - DATE columns: Converts string to DATE format (YYYY-MM-DD)
  - BOOLEAN columns: Converts to true/false
  - NUMERIC columns: Converts to float
  - BIGINT/INT/SMALLINT: Converted to integers
- If a row fails to insert, processing continues with the next row
- NULL/missing values are preserved during insertion
