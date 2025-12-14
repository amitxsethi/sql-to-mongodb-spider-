#!/usr/bin/env python3
"""
Script to convert SQL queries from Spider dataset to MongoDB queries
using the sql-to-mongo-db-query-converter tool.

Usage:
    python convert_spider_to_mongo.py --input spider_train.json --output mongo_queries.json
    python convert_spider_to_mongo.py --input spider_dev.json --output mongo_queries.json
"""

import json
import subprocess
import argparse
import os
import sys
from pathlib import Path

# Path to the converter JAR (check dist/ first, then target/)
_base_path = Path(__file__).parent
CONVERTER_JAR = _base_path / "dist" / "sql-to-mongo-db-query-converter-1.24-SNAPSHOT-standalone.jar"
if not CONVERTER_JAR.exists():
    CONVERTER_JAR = _base_path / "target" / "sql-to-mongo-db-query-converter-1.24-SNAPSHOT-standalone.jar"

def convert_sql_to_mongo(sql_query: str) -> dict:
    """
    Convert a single SQL query to MongoDB query using the JAR converter.
    
    Args:
        sql_query: The SQL query string to convert
        
    Returns:
        dict with 'success', 'mongo_query', and optionally 'error'
    """
    try:
        # Run the converter
        result = subprocess.run(
            ["java", "-jar", str(CONVERTER_JAR), "-sql", sql_query],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        output = result.stdout
        
        # Parse the output to extract the MongoDB query
        if "******Mongo Query:*********" in output:
            # Extract the query part after the marker
            parts = output.split("******Mongo Query:*********")
            if len(parts) > 1:
                mongo_query = parts[1].strip()
                return {
                    "success": True,
                    "mongo_query": mongo_query
                }
        
        # Check for errors
        if result.returncode != 0 or "Error" in output or "Exception" in output:
            return {
                "success": False,
                "error": result.stderr or output or "Unknown error"
            }
            
        return {
            "success": False,
            "error": f"Could not parse output: {output[:200]}"
        }
        
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Conversion timed out"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def load_spider_data(input_file: str) -> list:
    """Load Spider dataset JSON file."""
    with open(input_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def convert_spider_dataset(input_file: str, output_file: str, limit: int = None):
    """
    Convert all SQL queries from Spider dataset to MongoDB queries.
    
    Args:
        input_file: Path to Spider JSON file (train.json or dev.json)
        output_file: Path to output JSON file
        limit: Optional limit on number of queries to convert
    """
    # Check if JAR exists
    if not CONVERTER_JAR.exists():
        print(f"Error: Converter JAR not found at {CONVERTER_JAR}")
        print("Please build the project first with: mvn clean install -Dspotbugs.skip=true -DskipITs")
        sys.exit(1)
    
    print(f"Loading Spider data from {input_file}...")
    data = load_spider_data(input_file)
    
    if limit:
        data = data[:limit]
    
    print(f"Converting {len(data)} SQL queries to MongoDB...")
    
    results = []
    success_count = 0
    error_count = 0
    
    for i, item in enumerate(data):
        sql_query = item.get('query', item.get('sql', ''))
        question = item.get('question', '')
        db_id = item.get('db_id', '')
        
        if not sql_query:
            print(f"  [{i+1}/{len(data)}] Skipping - no SQL query found")
            continue
        
        print(f"  [{i+1}/{len(data)}] Converting: {sql_query[:60]}...")
        
        conversion = convert_sql_to_mongo(sql_query)
        
        result = {
            "id": i,
            "db_id": db_id,
            "question": question,
            "sql_query": sql_query,
            "mongo_query": conversion.get("mongo_query", ""),
            "success": conversion["success"],
            "error": conversion.get("error", "")
        }
        
        if conversion["success"]:
            success_count += 1
            print(f"       ✓ Success")
        else:
            error_count += 1
            print(f"       ✗ Error: {conversion.get('error', 'Unknown')[:50]}")
        
        results.append(result)
    
    # Save results
    print(f"\nSaving results to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"Conversion Summary:")
    print(f"  Total queries: {len(results)}")
    print(f"  Successful:    {success_count} ({100*success_count/len(results):.1f}%)")
    print(f"  Failed:        {error_count} ({100*error_count/len(results):.1f}%)")
    print(f"  Output saved:  {output_file}")
    print(f"{'='*50}")

def main():
    parser = argparse.ArgumentParser(
        description="Convert Spider dataset SQL queries to MongoDB queries"
    )
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Input Spider JSON file (train.json or dev.json)"
    )
    parser.add_argument(
        "--output", "-o",
        default="mongo_queries.json",
        help="Output JSON file for MongoDB queries"
    )
    parser.add_argument(
        "--limit", "-l",
        type=int,
        default=None,
        help="Limit number of queries to convert (for testing)"
    )
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"Error: Input file not found: {args.input}")
        sys.exit(1)
    
    convert_spider_dataset(args.input, args.output, args.limit)

if __name__ == "__main__":
    main()

