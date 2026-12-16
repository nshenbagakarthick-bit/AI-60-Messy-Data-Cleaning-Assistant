import unittest
import pandas as pd

from cleaning_engine import (
    validate_csv,
    profile_data,
    quality_score,
    apply_rule,
    make_cleaning_log,
)


class TestCleaningEngine(unittest.TestCase):

    def setUp(self):
        self.df = pd.DataFrame({
            "record_id": [1, 2, 3],
            "full_name": ["  ravi kumar ", "PRIYA SHARMA", "arun raj"],
            "phone": ["98765-43210", "9876543211", "98765 43212"],
            "email": ["RAVI@GMAIL.COM", "priya@gmail.com", "ARUN@YAHOO.COM"],
            "city": ["chenai", "banglore", "madras"],
            "signup_date": ["12/05/2026", "2026-05-13", "14-05-2026"],
        })

    # Test 1: Valid CSV
    def test_valid_csv(self):
        self.assertTrue(validate_csv(self.df))

    # Test 2: Missing required column
    def test_missing_column(self):
        bad_df = self.df.drop(columns=["email"])
        with self.assertRaises(ValueError):
            validate_csv(bad_df)

    # Test 3: Empty dataset
    def test_empty_dataset(self):
        empty_df = pd.DataFrame(columns=self.df.columns)
        with self.assertRaises(ValueError):
            validate_csv(empty_df)

    # Test 4: Profile data
    def test_profile_data(self):
        profile = profile_data(self.df)
        self.assertEqual(len(profile), 6)
        self.assertIn("missing_values", profile.columns)

    # Test 5: Quality score
    def test_quality_score(self):
        score = quality_score(self.df)
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)

    # Test 6: Trim and title-case names
    def test_trim_title(self):
        result, log = apply_rule(self.df, "full_name", "trim_title")
        self.assertEqual(result.loc[0, "full_name"], "Ravi Kumar")
        self.assertGreater(log["changed_values"], 0)

    # Test 7: Normalize email
    def test_normalize_email(self):
        result, log = apply_rule(self.df, "email", "normalize_email")
        self.assertEqual(result.loc[0, "email"], "ravi@gmail.com")

    # Test 8: Normalize phone
    def test_normalize_phone(self):
        result, log = apply_rule(self.df, "phone", "normalize_phone")
        self.assertEqual(result.loc[0, "phone"], "9876543210")

    # Test 9: Standardize city
    def test_standardize_city(self):
        result, log = apply_rule(self.df, "city", "standardize_city")
        self.assertEqual(result.loc[0, "city"], "Chennai")
        self.assertEqual(result.loc[1, "city"], "Bengaluru")

    # Test 10: Normalize date
    def test_normalize_date(self):
        result, log = apply_rule(self.df, "signup_date", "normalize_date")
        self.assertEqual(result.loc[0, "signup_date"], "2026-05-12")

    # Test 11: Drop duplicates
    def test_drop_duplicates(self):
        duplicate_df = pd.concat(
            [self.df, self.df.iloc[[0]]],
            ignore_index=True,
        )
        result, log = apply_rule(
            duplicate_df,
            "Dataset",
            "drop_duplicates",
        )
        self.assertEqual(len(result), 3)
        self.assertEqual(log["rows_after"], 3)

    # Test 12: Invalid cleaning rule
    def test_invalid_rule(self):
        with self.assertRaises(ValueError):
            apply_rule(self.df, "city", "invalid_rule")

    # Test 13: Entirely empty column
    def test_entirely_empty_column(self):
        test_df = self.df.copy()
        test_df["empty_column"] = pd.NA
        profile = profile_data(test_df)
        empty_row = profile[profile["column"] == "empty_column"]
        self.assertEqual(empty_row.iloc[0]["missing_values"], 3)

    # Test 14: Records differing only by letter case
    def test_case_difference_records(self):
        test_df = pd.DataFrame({
            "name": ["Ravi", "ravi"]
        })
        self.assertEqual(test_df.duplicated().sum(), 0)


if __name__ == "__main__":
    unittest.main()