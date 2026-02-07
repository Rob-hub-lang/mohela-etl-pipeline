"""
MOHELA ETL Pipeline - Master Execution Script
Runs the complete ETL workflow from start to finish
"""

import subprocess
import sys
from datetime import datetime

def run_script(script_name, description):
    """Run a Python script and handle errors"""
    print(f"\n{'='*60}")
    print(f"STEP: {description}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(
            [sys.executable, script_name],
            check=True,
            capture_output=False
        )
        print(f"SUCCESS: {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERROR: {description} failed")
        print(f"Error: {e}")
        return False

def main():
    """Main execution workflow"""
    start_time = datetime.now()
    
    print("\n" + "="*60)
    print("MOHELA ETL PIPELINE - FULL EXECUTION")
    print(f"Start Time: {start_time}")
    print("="*60)
    
    steps = [
        ("generate_sample_data.py", "Generate Sample Data"),
        ("create_schema.py", "Create Database Schema"),
        ("etl_pipeline.py", "Run ETL Pipeline"),
        ("run_analysis.py", "Run Analysis Queries")
    ]
    
    results = []
    for script, description in steps:
        success = run_script(script, description)
        results.append((description, success))
        if not success:
            print(f"\nABORTING: {description} failed")
            break
    
    # Summary
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print("\n" + "="*60)
    print("EXECUTION SUMMARY")
    print("="*60)
    for description, success in results:
        status = "PASS" if success else "FAIL"
        print(f"{status}: {description}")
    
    print(f"\nTotal Duration: {duration:.2f} seconds")
    print("="*60)

if __name__ == "__main__":
    main()