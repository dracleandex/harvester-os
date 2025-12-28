import pandas as pd
from loguru import logger
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.monitoring.data_validator import DataValidator

def run_report():
    input_file = "data/processed/final_details.csv"
    if not os.path.exists(input_file):
        logger.error(f"❌ Cannot find {input_file}. Run the full harvest first!")
        return

    df = pd.read_csv(input_file)
    validator = DataValidator()
    
    total_records = len(df)
    issues_breakdown = {
        "Missing description": 0,
        "Invalid price format": 0,
        "Missing UPC": 0
    }
    valid_count = 0

    logger.info("🧐 Starting Data Quality Audit...")

    for _, row in df.iterrows():
        report = validator.validate_book(row.to_dict())
        if report['is_valid']:
            valid_count += 1
        else:
            for issue in report['issues']:
                if issue in issues_breakdown:
                    issues_breakdown[issue] += 1
                else:
                    issues_breakdown[issue] = issues_breakdown.get(issue, 0) + 1

    # CALCULATE QUALITY SCORE
    quality_score = (valid_count / total_records) * 100

    # PRINT THE OFFICIAL REPORT
    print("\nData Quality Report")
    print("===================")
    print(f"Total records: {total_records}")
    print(f"Valid records: {valid_count} ({valid_count/total_records:.1%})")
    print(f"Issues found: {total_records - valid_count}")
    print("\nIssues breakdown:")
    for issue, count in issues_breakdown.items():
        print(f"- {issue}: {count}")
    print(f"\nOverall quality score: {quality_score:.1f}/100")

if __name__ == "__main__":
    run_report()