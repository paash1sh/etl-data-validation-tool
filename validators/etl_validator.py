"""
ETL Data Validation Tool
Compares source vs destination data across ETL pipelines
Supports CSV, Excel, SQL, and Salesforce sources
"""

import pandas as pd
import numpy as np
import os
import json
from datetime import datetime


class ETLValidator:

    def __init__(self, source_name="source", target_name="target"):
        self.source_name = source_name
        self.target_name = target_name
        self.results = []

    def load_csv(self, filepath, **kwargs):
        return pd.read_csv(filepath, **kwargs)

    def load_excel(self, filepath, sheet_name=0, **kwargs):
        return pd.read_excel(filepath, sheet_name=sheet_name, **kwargs)

    def load_sql(self, query, connection):
        return pd.read_sql(query, connection)

    def validate_row_counts(self, source_df, target_df):
        """Check row counts match between source and target"""
        src_count = len(source_df)
        tgt_count = len(target_df)
        passed = src_count == tgt_count

        result = {
            "check": "row_count",
            "source": src_count,
            "target": tgt_count,
            "passed": passed,
            "difference": abs(src_count - tgt_count)
        }
        self.results.append(result)

        icon = "✅" if passed else "❌"
        print(f"  {icon} Row count — Source: {src_count}, Target: {tgt_count}")
        if not passed:
            print(f"     Difference: {result['difference']} rows")
        return result

    def validate_column_completeness(self, source_df, target_df):
        """Check all source columns exist in target"""
        source_cols = set(source_df.columns.tolist())
        target_cols = set(target_df.columns.tolist())
        missing = source_cols - target_cols
        extra = target_cols - source_cols
        passed = len(missing) == 0

        result = {
            "check": "column_completeness",
            "source_columns": len(source_cols),
            "target_columns": len(target_cols),
            "missing_in_target": list(missing),
            "extra_in_target": list(extra),
            "passed": passed
        }
        self.results.append(result)

        icon = "✅" if passed else "❌"
        print(f"  {icon} Columns — Source: {len(source_cols)}, Target: {len(target_cols)}")
        if missing:
            print(f"     Missing in target: {missing}")
        if extra:
            print(f"     Extra in target: {extra}")
        return result

    def validate_null_counts(self, source_df, target_df, columns=None):
        """Compare null counts per column"""
        cols = columns or list(set(source_df.columns) & set(target_df.columns))
        mismatches = []

        for col in cols:
            src_nulls = source_df[col].isnull().sum()
            tgt_nulls = target_df[col].isnull().sum()
            if src_nulls != tgt_nulls:
                mismatches.append({
                    "column": col,
                    "source_nulls": int(src_nulls),
                    "target_nulls": int(tgt_nulls)
                })

        passed = len(mismatches) == 0
        result = {
            "check": "null_counts",
            "passed": passed,
            "mismatches": mismatches
        }
        self.results.append(result)

        icon = "✅" if passed else "❌"
        print(f"  {icon} Null counts — {len(mismatches)} column(s) with differences")
        for m in mismatches[:3]:
            print(f"     {m['column']}: source={m['source_nulls']}, target={m['target_nulls']}")
        return result

    def validate_numeric_aggregates(self, source_df, target_df, numeric_columns):
        """Compare sum, mean, min, max for numeric columns"""
        results = []
        for col in numeric_columns:
            if col not in source_df.columns or col not in target_df.columns:
                continue
            src = source_df[col].dropna()
            tgt = target_df[col].dropna()
            check = {
                "column": col,
                "sum_match": round(float(src.sum()), 2) == round(float(tgt.sum()), 2),
                "mean_match": round(float(src.mean()), 2) == round(float(tgt.mean()), 2),
                "min_match": float(src.min()) == float(tgt.min()),
                "max_match": float(src.max()) == float(tgt.max()),
                "source_sum": round(float(src.sum()), 2),
                "target_sum": round(float(tgt.sum()), 2),
            }
            check["passed"] = all([check["sum_match"], check["mean_match"],
                                   check["min_match"], check["max_match"]])
            results.append(check)

            icon = "✅" if check["passed"] else "❌"
            print(f"  {icon} {col} — sum: {check['source_sum']} vs {check['target_sum']}")

        self.results.append({"check": "numeric_aggregates", "results": results})
        return results

    def validate_duplicate_keys(self, df, key_column, label=""):
        """Check for duplicate values in key column"""
        dupes = df[df.duplicated(subset=[key_column], keep=False)]
        passed = len(dupes) == 0

        result = {
            "check": "duplicate_keys",
            "label": label,
            "key_column": key_column,
            "duplicate_count": len(dupes),
            "passed": passed
        }
        self.results.append(result)

        icon = "✅" if passed else "❌"
        print(f"  {icon} Duplicates in {label} [{key_column}]: {len(dupes)} found")
        return result

    def validate_referential_integrity(self, source_df, target_df, key_column):
        """Check all source keys exist in target"""
        source_keys = set(source_df[key_column].dropna().tolist())
        target_keys = set(target_df[key_column].dropna().tolist())
        missing_keys = source_keys - target_keys
        passed = len(missing_keys) == 0

        result = {
            "check": "referential_integrity",
            "key_column": key_column,
            "missing_keys_count": len(missing_keys),
            "missing_keys_sample": list(missing_keys)[:5],
            "passed": passed
        }
        self.results.append(result)

        icon = "✅" if passed else "❌"
        print(f"  {icon} Referential integrity [{key_column}]: {len(missing_keys)} missing keys")
        return result

    def generate_report(self, output_path=None):
        """Generate validation summary report"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.get("passed", False))
        failed = total - passed

        report = {
            "generated_at": datetime.now().isoformat(),
            "source": self.source_name,
            "target": self.target_name,
            "summary": {
                "total_checks": total,
                "passed": passed,
                "failed": failed,
                "pass_rate": f"{(passed/total*100):.1f}%" if total > 0 else "N/A"
            },
            "checks": self.results
        }

        print(f"\n{'='*40}")
        print(f"  Validation Summary")
        print(f"{'='*40}")
        print(f"  Total checks : {total}")
        print(f"  Passed       : {passed} ✅")
        print(f"  Failed       : {failed} ❌")
        print(f"  Pass rate    : {report['summary']['pass_rate']}")

        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, "w") as f:
                json.dump(report, f, indent=2)
            print(f"\n  Report saved: {output_path}")

        return report
# row count
# columns nulls
# aggregates
# integrity
# report
# refactor
