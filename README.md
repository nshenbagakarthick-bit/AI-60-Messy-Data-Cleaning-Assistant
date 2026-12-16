# AI-60: Messy Data Cleaning Assistant

An AI-powered CSV data cleaning assistant built using Python, Streamlit, Pandas, and the Groq API.

## 1. Problem Statement

Messy datasets often contain missing values, duplicate records, inconsistent formatting, spelling variations, and incorrect data formats.

Manually identifying and correcting these problems takes time.

This project helps users analyse messy CSV files and receive AI-powered cleaning suggestions. Users can review and approve suggestions before any cleaning rule is applied.

## 2. Features

- Upload CSV files.
- Validate required columns.
- Preview uploaded data.
- Detect missing values and duplicate records.
- Generate AI cleaning suggestions using Groq.
- Review and approve suggested cleaning rules.
- Clean data using Pandas.
- Compare original and cleaned datasets.
- Calculate data quality scores.
- Download cleaned CSV files.
- Download cleaning logs.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application |
| Pandas | Data analysis and cleaning |
| Groq API | AI-powered suggestions |
| python-dotenv | Environment variable management |

## 4. Dataset

The project uses a synthetic contact dataset named `messy_contacts.csv`.

It contains more than 100 sample records with these columns:

- record_id
- full_name
- phone
- email
- city
- signup_date

The dataset includes intentionally introduced formatting issues, missing values, duplicate records, and city spelling variations.

No real personal information is used.

## 5. Project Workflow

1. Upload a CSV file.
2. Validate the dataset.
3. Analyse missing values, duplicates, and column information.
4. Send only column names and a small sample to the Groq API.
5. Receive cleaning suggestions in JSON format.
6. Review and approve the suggestions.
7. Apply approved rules using Pandas.
8. View the before-and-after results.
9. Download the cleaned dataset and cleaning log.

## 6. AI Prompt Design

The prompt is stored in:

`prompts/cleaning_prompt.txt`

The AI is instructed to:
- Identify possible data-quality issues.
- Return suggestions in JSON format.
- Use only supported cleaning rules.
- Avoid rewriting the complete dataset.
- Return an empty list when no clear issue is found.

## 7. AI Model

Model: `llama-3.3-70b-versatile`

Provider: Groq API

## 8. Testing

Automated tests are available in:

`tests/test_cleaning_engine.py`

The tests cover:
- CSV validation
- Missing required columns
- Empty datasets
- Data profiling
- Quality score
- Name, phone, email, city, and date cleaning
- Duplicate removal
- Invalid cleaning rules
- Entirely empty columns
- Records differing only by letter case

Test execution results will be recorded in `test-log.md` after running the tests.

## 9. Responsible AI

- The complete CSV file is never sent to the AI model.
- Only column names and a small sample are sent.
- AI suggestions are not applied automatically.
- Users must approve cleaning rules.
- All actual data transformations are performed using Pandas.
- Cleaning operations are recorded in a log.
- Synthetic data is used for demonstration.

## 10. Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-60-Messy-Data-Cleaning-Assistant
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file and add:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```

Run the application:

```bash
streamlit run app.py
```

## 11. Live Application

Streamlit deployment link: To be added after deployment.

## 12. Future Improvements

- More data validation rules.
- Additional supported file formats.
- Better invalid-format detection.
- More detailed data quality reports.
- Improved cleaning suggestions.