# AI-60 Data Cleaning Assistant – Test Log

## Project Information

- Project: AI Messy Data Cleaning Assistant
- Dataset: messy_contacts.csv
- Testing framework: Python unittest
- Cleaning library: Pandas

## Test Cases

| No. | Test Case | Expected Result | Status |
|---|---|---|---|
| 1 | Valid CSV | Validation successful | Pending |
| 2 | Missing required column | Raise validation error | Pending |
| 3 | Empty dataset | Raise validation error | Pending |
| 4 | Profile data | Display column statistics | Pending |
| 5 | Quality score | Return score between 0 and 100 | Pending |
| 6 | Trim and title-case names | Correct name formatting | Pending |
| 7 | Normalize email | Convert email to lowercase | Pending |
| 8 | Normalize phone | Remove formatting characters | Pending |
| 9 | Standardize city | Convert city variants to standard names | Pending |
| 10 | Normalize date | Convert supported dates to YYYY-MM-DD | Pending |
| 11 | Drop duplicates | Remove exact duplicate records | Pending |
| 12 | Invalid cleaning rule | Raise an error | Pending |
| 13 | Entirely empty column | Detect all missing values | Pending |
| 14 | Records differing only by letter case | Keep both records distinct | Pending |

## Prompt Improvement

Initial prompt:
- Asked the AI to identify data-quality problems and return supported cleaning suggestions as JSON.

Improvement:
- To be completed after the first test run.

Retest result:
- To be recorded after changing the prompt and running the tests again.

## Testing Summary

All test results will be updated after executing the automated test suite.