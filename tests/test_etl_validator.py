import pytest
import pandas as pd
import numpy as np
from validators.etl_validator import ETLValidator


@pytest.fixture
def sample_source():
    return pd.DataFrame({
        "id": [1, 2, 3, 4, 5],
        "name": ["Alice", "Bob", "Charlie", "Diana", "Eve"],
        "amount": [100.0, 200.0, 150.0, 300.0, 250.0],
        "status": ["active", "active", "inactive", "active", "inactive"],
        "email": ["a@test.com", "b@test.com", "c@test.com", "d@test.com", "e@test.com"]
    })


@pytest.fixture
def sample_target(sample_source):
    return sample_source.copy()


@pytest.fixture
def validator():
    return ETLValidator(source_name="test_source", target_name="test_target")


class TestRowCountValidation:

    def test_matching_row_counts_pass(self, validator, sample_source, sample_target):
        result = validator.validate_row_counts(sample_source, sample_target)
        assert result["passed"] is True
        assert result["difference"] == 0

    def test_mismatched_row_counts_fail(self, validator, sample_source):
        target = sample_source.iloc[:3].copy()
        result = validator.validate_row_counts(sample_source, target)
        assert result["passed"] is False
        assert result["difference"] == 2


class TestColumnCompleteness:

    def test_matching_columns_pass(self, validator, sample_source, sample_target):
        result = validator.validate_column_completeness(sample_source, sample_target)
        assert result["passed"] is True
        assert len(result["missing_in_target"]) == 0

    def test_missing_column_fails(self, validator, sample_source, sample_target):
        target = sample_target.drop(columns=["email"])
        result = validator.validate_column_completeness(sample_source, target)
        assert result["passed"] is False
        assert "email" in result["missing_in_target"]


class TestNumericAggregates:

    def test_matching_aggregates_pass(self, validator, sample_source, sample_target):
        results = validator.validate_numeric_aggregates(sample_source, sample_target, ["amount"])
        assert results[0]["passed"] is True
        assert results[0]["sum_match"] is True

    def test_mismatched_sum_fails(self, validator, sample_source):
        target = sample_source.copy()
        target.loc[0, "amount"] = 999.0
        results = validator.validate_numeric_aggregates(sample_source, target, ["amount"])
        assert results[0]["passed"] is False
        assert results[0]["sum_match"] is False


class TestDuplicateKeys:

    def test_no_duplicates_pass(self, validator, sample_source):
        result = validator.validate_duplicate_keys(sample_source, "id", "source")
        assert result["passed"] is True
        assert result["duplicate_count"] == 0

    def test_with_duplicates_fail(self, validator, sample_source):
        duped = pd.concat([sample_source, sample_source.iloc[:2]])
        result = validator.validate_duplicate_keys(duped, "id", "source_with_dupes")
        assert result["passed"] is False
        assert result["duplicate_count"] > 0


class TestReferentialIntegrity:

    def test_all_keys_present_pass(self, validator, sample_source, sample_target):
        result = validator.validate_referential_integrity(sample_source, sample_target, "id")
        assert result["passed"] is True

    def test_missing_keys_fail(self, validator, sample_source):
        target = sample_source.iloc[2:].copy()
        result = validator.validate_referential_integrity(sample_source, target, "id")
        assert result["passed"] is False
        assert result["missing_keys_count"] == 2
# tests
# float fix
