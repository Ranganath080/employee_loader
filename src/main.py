import sys
import argparse
import shutil
from pathlib import Path
from typing import List, Tuple, Optional
import pandas as pd
import pyodbc


def extract_network_files(network_path: str, file_type: str = None) -> List[Path]:
    """
    List all files in a network location (UNC path or local path).

    Args:
        network_path: UNC path (e.g., \\\\server\\share) or local path
        file_type: Optional file extension to filter by (e.g., 'csv', 'json')

    Returns:
        List of Path objects for files in the directory

    Raises:
        FileNotFoundError: If the network path does not exist or is inaccessible
        PermissionError: If access is denied to the network path
    """
    try:
        input_dir = Path(network_path)

        if not input_dir.exists():
            raise FileNotFoundError(f"Network path does not exist: {network_path}")

        if not input_dir.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {network_path}")

        # List all files in the directory
        files = [f for f in input_dir.iterdir() if f.is_file()]

        # Filter by file type if specified
        if file_type:
            # Normalize file_type (remove leading dot if present)
            ext = f".{file_type.lstrip('.')}"
            files = [f for f in files if f.suffix.lower() == ext.lower()]
            print(f"Filtered to {len(files)} files with type: {file_type}")

        print(f"Found {len(files)} files in {network_path}")
        return sorted(files)

    except PermissionError as e:
        print(
            f"ERROR: Permission denied accessing {network_path}: {e}", file=sys.stderr
        )
        raise
    except Exception as e:
        print(f"ERROR: Failed to list files from {network_path}: {e}", file=sys.stderr)
        raise


def extract_file_bytes(file_path: Path) -> bytes:
    """
    Read file content from a network or local path.

    Args:
        file_path: Path object pointing to the file

    Returns:
        File content as bytes

    Raises:
        FileNotFoundError: If the file does not exist
        PermissionError: If access is denied
    """
    try:
        print(f"Reading file: {file_path.name}")
        content = file_path.read_bytes()
        print(f"Successfully read {len(content)} bytes from {file_path.name}")
        return content

    except PermissionError as e:
        print(f"ERROR: Permission denied reading {file_path}: {e}", file=sys.stderr)
        raise
    except Exception as e:
        print(f"ERROR: Failed to read {file_path}: {e}", file=sys.stderr)
        raise


def transform_to_dataframe(file_path: Path) -> Optional[pd.DataFrame]:
    """
    Read file into a pandas DataFrame based on file extension.

    Supported formats:
    - CSV (.csv)
    - JSON (.json)
    - XML (.xml)
    - Parquet (.parquet)

    Args:
        file_path: Path object pointing to the file

    Returns:
        pandas DataFrame if successful, None if file type is not supported

    Raises:
        Exception: If file reading or parsing fails
    """
    try:
        file_ext = file_path.suffix.lower()
        print(f"Reading {file_path.name} into DataFrame...")

        if file_ext == ".csv":
            df = pd.read_csv(file_path)
            print(f"  ✓ CSV loaded: {len(df)} rows, {len(df.columns)} columns")
            return df

        elif file_ext == ".json":
            df = pd.read_json(file_path)
            print(f"  ✓ JSON loaded: {len(df)} rows, {len(df.columns)} columns")
            return df

        elif file_ext == ".xml":
            df = pd.read_xml(file_path)
            print(f"  ✓ XML loaded: {len(df)} rows, {len(df.columns)} columns")
            return df

        elif file_ext == ".parquet":
            df = pd.read_parquet(file_path)
            print(f"  ✓ Parquet loaded: {len(df)} rows, {len(df.columns)} columns")
            return df

        else:
            print(
                f"  ⚠ Unsupported file type: {file_ext}. Supported types: csv, json, xml, parquet",
                file=sys.stderr,
            )
            return None

    except Exception as e:
        print(
            f"ERROR: Failed to read {file_path.name} into DataFrame: {e}",
            file=sys.stderr,
        )
        raise


def transform_connection_string(
    host: str,
    port: int,
    user: str,
    password: str,
    database: str,
    driver: str = "PostgreSQL Unicode",
) -> str:
    """
    Build pyodbc connection string for PostgreSQL.

    Args:
        host: Database host
        port: Database port (default 5432)
        user: Database user
        password: Database password
        database: Database name
        driver: ODBC driver name (default: PostgreSQL Unicode)

    Returns:
        pyodbc connection string
    """
    return f"Driver={{{driver}}};Server={host};Port={port};Database={database};UID={user};PWD={password};"


def load_employee_data(
    df: pd.DataFrame,
    table_name: str,
    connection_string: str,
    if_exists: str = "append",
) -> bool:
    """
    Load pandas DataFrame into existing PostgreSQL employee table using pyodbc.

    Maps DataFrame columns to the following table schema:
    - id (INT) - Primary Key
    - aadhar (BIGINT)
    - age (SMALLINT)
    - salary (NUMERIC 10,2)
    - gender (CHAR 1)
    - firstname (VARCHAR 255)
    - lastname (VARCHAR 255)
    - address (TEXT)
    - dob (DATE)
    - doj (DATE)
    - active (BOOLEAN)

    Args:
        df: DataFrame to load
        table_name: Target table name in PostgreSQL
        connection_string: pyodbc connection string
        if_exists: How to behave if table exists: 'replace', 'append', 'fail'

    Returns:
        True if successful, False otherwise

    Raises:
        pyodbc.Error: If database connection or operation fails
    """
    try:
        print(f"Connecting to PostgreSQL database via pyodbc...")
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()

        # Test connection
        cursor.execute("SELECT 1")
        cursor.fetchone()
        print(f"  OK Connected successfully")

        # Check if table exists
        cursor.execute(
            f"SELECT COUNT(*) FROM information_schema.tables WHERE table_name = '{table_name}'"
        )
        table_exists = cursor.fetchone()[0] > 0

        if not table_exists:
            print(
                f"  ERROR: Table '{table_name}' does not exist. Please create it first."
            )
            raise ValueError(f"Table '{table_name}' does not exist")

        # Get table columns
        cursor.execute(
            f"SELECT column_name FROM information_schema.columns WHERE table_name = '{table_name}' ORDER BY ordinal_position"
        )
        db_columns = [row[0] for row in cursor.fetchall()]
        print(f"  Table '{table_name}' exists with columns: {db_columns}")

        # Validate DataFrame has the required columns
        df_columns_lower = [col.lower() for col in df.columns]
        missing_cols = [
            col for col in db_columns if col.lower() not in df_columns_lower
        ]

        if missing_cols:
            print(f"  WARNING: DataFrame missing columns: {missing_cols}")
            print(f"  Available DataFrame columns: {list(df.columns)}")

        # Create column mapping (DataFrame column -> Database column)
        column_mapping = {}
        for db_col in db_columns:
            # Find matching DataFrame column (case-insensitive)
            for df_col in df.columns:
                if df_col.lower() == db_col.lower():
                    column_mapping[db_col] = df_col
                    break

        print(f"  Column mapping: {column_mapping}")

        # Load DataFrame to database
        print(f"Loading {len(df)} rows into table '{table_name}'...")

        # Insert data row by row
        rows_inserted = 0
        rows_failed = 0

        for idx, row in df.iterrows():
            try:
                # Build insert statement with only mapped columns
                insert_cols = []
                insert_values = []

                for db_col in db_columns:
                    if db_col in column_mapping:
                        df_col = column_mapping[db_col]
                        value = row[df_col]

                        # Handle NULL/NaN values
                        if pd.isna(value):
                            insert_cols.append(db_col)
                            insert_values.append(None)
                        else:
                            # Type conversions based on database column
                            if db_col in ["dob", "doj"]:
                                # Convert to DATE format
                                value = pd.to_datetime(value).date()
                            elif db_col == "active":
                                # Convert to BOOLEAN
                                value = bool(value)
                            elif db_col == "salary":
                                # Convert to NUMERIC(10,2)
                                value = float(value)
                            elif db_col in ["age"]:
                                # Convert to SMALLINT
                                value = int(value)
                            elif db_col in ["id", "aadhar"]:
                                # Convert to INT/BIGINT
                                value = int(value)
                            elif db_col == "gender":
                                # Ensure single character
                                value = str(value)[0] if str(value) else None

                            insert_cols.append(db_col)
                            insert_values.append(value)

                # Build INSERT statement
                col_names = ", ".join(insert_cols)
                placeholders = ", ".join(["?" for _ in insert_cols])
                insert_sql = (
                    f"INSERT INTO {table_name} ({col_names}) VALUES ({placeholders})"
                )

                cursor.execute(insert_sql, insert_values)
                rows_inserted += 1

            except Exception as row_error:
                print(f"  WARNING: Row {idx} insert failed: {row_error}")
                rows_failed += 1
                continue

        conn.commit()
        print(
            f"  OK Successfully loaded {rows_inserted} rows to {table_name} ({rows_failed} failed)"
        )

        cursor.close()
        conn.close()
        return True

    except pyodbc.Error as e:
        print(f"ERROR: Database operation failed: {e}", file=sys.stderr)
        raise
    except Exception as e:
        print(f"ERROR: Failed to load DataFrame to PostgreSQL: {e}", file=sys.stderr)
        raise


def etl_process(
    input_location: str,
    output_location: str = None,
    file_type: str = None,
    db_connection_string: str = None,
    db_table_name: str = None,
) -> str:
    """
    Extract data from a network location into DataFrames and optionally save to output location or PostgreSQL.

    Args:
        input_location: Network path to input directory
        output_location: Optional path to copy/save processed files to
        file_type: Optional file type to filter by
        db_connection_string: Optional PostgreSQL connection string for database loading
        db_table_name: Target table name for database loading

    Returns:
        Summary message of extraction results
    """
    print(f"\nExtracting data from {input_location}")
    print(f"File type filter: {file_type}")
    print(f"Output location: {output_location}")
    print(f"Database table: {db_table_name}")

    try:
        # List files from network location
        files = extract_network_files(input_location, file_type)

        if not files:
            return f"No files found in {input_location}"

        # Process each file into DataFrame
        dataframes = {}
        processed_count = 0

        for file_path in files:
            try:
                # Read file into DataFrame
                df = transform_to_dataframe(file_path)

                if df is not None:
                    dataframes[file_path.name] = df

                    # Display DataFrame info
                    print(f"  Columns: {list(df.columns)}")
                    if len(df) > 0:
                        print(f"  First row: {df.iloc[0].to_dict()}")

                    # Save to output location (always)
                    output_dir = Path(output_location)
                    output_dir.mkdir(parents=True, exist_ok=True)
                    output_file = output_dir / file_path.name

                    # Preserve original file format when saving
                    if file_path.suffix.lower() == ".csv":
                        df.to_csv(output_file, index=False)
                    elif file_path.suffix.lower() == ".json":
                        df.to_json(output_file, orient="records", indent=2)
                    elif file_path.suffix.lower() == ".xml":
                        df.to_xml(output_file, index=False)
                    elif file_path.suffix.lower() == ".parquet":
                        df.to_parquet(output_file, index=False)

                    print(f"  Saved to {output_file}")

                    # Load to PostgreSQL (always)
                    try:
                        load_employee_data(
                            df, db_table_name, db_connection_string, if_exists="append"
                        )
                    except Exception as db_error:
                        print(
                            f"ERROR: Failed to load {file_path.name} to database: {db_error}",
                            file=sys.stderr,
                        )
                        raise

                    processed_count += 1

            except Exception as e:
                print(f"WARNING: Skipping {file_path.name}: {e}", file=sys.stderr)
                continue

        result = f"Successfully processed {processed_count}/{len(files)} files from {input_location} into {len(dataframes)} DataFrames"
        print(f"\n{result}")

        # Display summary of loaded dataframes
        if dataframes:
            print("\nLoaded DataFrames:")
            for filename, df in dataframes.items():
                print(f"  - {filename}: {len(df)} rows × {len(df.columns)} columns")

        return result

    except Exception as e:
        error_msg = f"Failed to extract data: {e}"
        print(f"ERROR: {error_msg}", file=sys.stderr)
        sys.exit(1)


def main():
    """
    Main entry point. Parse command-line arguments and orchestrate data extraction.
    """
    parser = argparse.ArgumentParser(
        description="Load employee data from network location",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Load CSV files to PostgreSQL
  python main.py \\
    --input-location \\\\\\\\server\\\\share\\\\input \\
    --output-location \\\\\\\\server\\\\share\\\\output \\
    --file-type csv \\
    --db-host localhost --db-port 5432 \\
    --db-user admin --db-password secret \\
    --db-name employee_db --db-table employee \\
    --db-driver "PostgreSQL Unicode"

  # Load JSON files from local directory
  python main.py \\
    --input-location ./test_data \\
    --output-location ./output \\
    --file-type json \\
    --db-host 192.168.1.100 --db-port 5432 \\
    --db-user etl_user --db-password pass123 \\
    --db-name prod_db --db-table employee \\
    --db-driver "PostgreSQL Unicode"

  # Process Parquet files (with alternative ANSI driver)
  python main.py \\
    --input-location ./data/parquet \\
    --output-location ./data/processed \\
    --file-type parquet \\
    --db-host localhost --db-port 5432 \\
    --db-user admin --db-password secret \\
    --db-name employee_db --db-table employee \\
    --db-driver "PostgreSQL ANSI"
        """,
    )

    parser.add_argument(
        "--input-location",
        required=True,
        help="Network path to input directory (UNC path or local path)",
    )
    parser.add_argument(
        "--output-location",
        required=True,
        help="Network path to copy/save processed files to",
    )
    parser.add_argument(
        "--file-type",
        required=True,
        help="File type filter (csv, json, xml, or parquet)",
    )
    parser.add_argument(
        "--db-host",
        required=True,
        help="PostgreSQL database host",
    )
    parser.add_argument(
        "--db-port",
        type=int,
        required=True,
        help="PostgreSQL database port",
    )
    parser.add_argument(
        "--db-user",
        required=True,
        help="PostgreSQL database user",
    )
    parser.add_argument(
        "--db-password",
        required=True,
        help="PostgreSQL database password",
    )
    parser.add_argument(
        "--db-name",
        required=True,
        help="PostgreSQL database name",
    )
    parser.add_argument(
        "--db-table",
        required=True,
        help="PostgreSQL target table name",
    )
    parser.add_argument(
        "--db-driver",
        required=True,
        default="PostgreSQL Unicode",
        help="ODBC driver name for PostgreSQL (e.g., 'PostgreSQL Unicode', 'PostgreSQL ANSI', 'PostgreSQL ANSI(x64)', 'PostgreSQL Unicode(x64)')",
    )

    args = parser.parse_args()

    print("=" * 60)
    print("Employee Loader - Network File Extraction")
    print("=" * 60)

    try:
        # Build database connection string
        db_connection_string = transform_connection_string(
            host=args.db_host,
            port=args.db_port,
            user=args.db_user,
            password=args.db_password,
            database=args.db_name,
            driver=args.db_driver,
        )
        print(f"Database loading enabled: {args.db_host}:{args.db_port}/{args.db_name}")
        print(f"ODBC Driver: {args.db_driver}")

        etl_process(
            input_location=args.input_location,
            output_location=args.output_location,
            file_type=args.file_type,
            db_connection_string=db_connection_string,
            db_table_name=args.db_table,
        )
    except Exception as e:
        print(f"\nFATAL ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
