#!/usr/bin/env python3
"""
Generate test data in Parquet format from JSON data.
Run this script to create employees_sample.parquet from the JSON source.
"""

import pandas as pd
import os
from pathlib import Path

def generate_parquet_from_json():
    """Convert JSON test data to Parquet format."""
    
    # Get the test_data directory
    test_data_dir = Path(__file__).parent / "test_data"
    json_file = test_data_dir / "employees_sample.json"
    parquet_file = test_data_dir / "employees_sample.parquet"
    
    if not json_file.exists():
        print(f"ERROR: {json_file} not found")
        return False
    
    try:
        # Read JSON file into DataFrame
        print(f"Reading {json_file}...")
        df = pd.read_json(json_file)
        
        # Convert date columns to datetime for better storage in Parquet
        df['dob'] = pd.to_datetime(df['dob'])
        df['doj'] = pd.to_datetime(df['doj'])
        
        # Write to Parquet
        print(f"Writing {parquet_file}...")
        df.to_parquet(parquet_file, index=False)
        
        print(f"✓ Successfully created {parquet_file}")
        print(f"  - {len(df)} rows")
        print(f"  - {len(df.columns)} columns")
        print(f"  - Columns: {list(df.columns)}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Failed to generate Parquet file: {e}")
        return False

if __name__ == "__main__":
    success = generate_parquet_from_json()
    exit(0 if success else 1)
