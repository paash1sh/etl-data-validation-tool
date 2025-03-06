# etl-data-validation-tool

A reusable Python validation framework for comparing source vs destination data across ETL pipelines. Built during data migration projects at RE-Bath/ARGS Construction to ensure data integrity after Informatica and Talend pipeline runs.

## Tech Stack

- Python 3.12
- Pandas 2.0.x
- NumPy 1.24.x
- SQLAlchemy 2.0.x
- pytest 7.4.0
- GitHub Actions CI

## Validation Checks

| Check | Description |
|-------|-------------|
| Row Count | Source vs target record counts |
| Column Completeness | All source columns present in target |
| Null Counts | Null distribution per column |
| Numeric Aggregates | Sum, mean, min, max comparison |
| Duplicate Keys | Detect duplicate primary keys |
| Referential Integrity | All source keys exist in target |

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
```

## Usage

```python
from validators.etl_validator import ETLValidator
import pandas as pd

validator = ETLValidator(source_name="Salesforce", target_name="PostgreSQL")

source_df = pd.read_csv("source_data.csv")
target_df = pd.read_csv("target_data.csv")

validator.validate_row_counts(source_df, target_df)
validator.validate_column_completeness(source_df, target_df)
validator.validate_numeric_aggregates(source_df, target_df, ["amount", "revenue"])
validator.validate_duplicate_keys(target_df, "id", "target")
validator.validate_referential_integrity(source_df, target_df, "id")

validator.generate_report(output_path="reports/validation_report.json")
```

## Running Tests

```bash
pytest tests/ -v
pytest tests/ -v --html=reports/report.html
```
# readme
