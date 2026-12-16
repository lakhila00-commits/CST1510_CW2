# UK Road Safety Intelligence Hub

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)](https://www.python.org/) [![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B)](https://streamlit.io/) [![Tests](https://img.shields.io/badge/tests-23%20passed-1f8a70)](#testing)

A secure Streamlit application for exploring official Department for Transport (DfT) STATS19 personal-injury collision records in Great Britain. It combines reproducible data processing, authenticated private notes, dashboard analytics, map exploration and an optional AI explanation tool.

## Important data scope

The included pipeline downloads the final validated 2025 DfT collision file (101,525 imported collisions in the verified local run). STATS19 covers police-reported personal-injury collisions on public roads in **Great Britain**, not the whole UK. It uses coded public fields decoded from the official data guide. The data is available under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Tutor approval for using this independent dataset is still outstanding.

## Features

- Secure registration and login using salted bcrypt hashes.
- Official-data downloader with timeout, HTTP status checking and safe partial-download cleanup.
- Separate raw and cleaned CSVs with validation, duplicate detection and transformation reporting.
- SQLite database with parameterised SQL and user-owned Create, Read, Update and Delete records.
- Protected dashboard filters, KPIs, responsive charts, data search and CSV export.
- Geographic point map with coordinate validation and performance sampling.
- Optional AI assistant grounded in computed figures; it works safely without an API key.

## Technology stack

| Area | Technology |
|---|---|
| Language | Python 3.14 locally; Python 3.11+ supported |
| Web interface | Streamlit |
| Data and charts | pandas, Streamlit charts |
| Database | SQLite with foreign keys |
| Security | bcrypt, parameterised SQL, Streamlit secrets |
| Testing | pytest with temporary databases and mocked services |

## Installation and use

```bash
git clone https://github.com/lakhila00-commits/CST1510_CW2.git
cd CST1510_CW2
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python fetch_data.py
python load_data.py
streamlit run main.py
```

On Windows, activate the environment with `.venv\Scripts\activate` instead of `source .venv/bin/activate`.

The first app start checks whether collision data is available. If the local database is empty, it downloads, validates and imports the official file once. This may take a short time on a fresh Streamlit Cloud deployment.

Run tests without downloading data:

```bash
python -m pytest -v
```

## Usage

1. Register a unique account and log in.
2. Open the dashboard and use filters to explore consistent KPIs and charts.
3. Search the collision explorer and download matching records as CSV.
4. Create private safety notes, or find an official collision ID and copy it into a user-owned editable working copy; official DfT rows stay read-only.
5. Use the map for representative collision locations and optional AI chat for grounded explanations.

## Project structure

The `app_model/` package holds data ingestion, database, authentication, analytics, UI and AI services. `pages/` contains protected Streamlit views; `DATA/` contains ignored downloaded CSV files and the local database; `tests/` holds isolated pytest tests; `docs/` contains coursework evidence.

## Configuration

AI chat is optional. Copy `.streamlit/secrets.example.toml` to `.streamlit/secrets.toml`, then set an `OPENAI_API_KEY`. This file is ignored by Git. Never commit keys, database files or raw downloaded data.

## Security

Passwords are never stored or logged in plain text. bcrypt hashing is one-way; `gensalt()` ensures unique salts and `checkpw()` compares a login candidate with the stored hash. SQL values always use `?` placeholders, preventing user input from being interpreted as SQL. Update and delete queries include both record ID and owner ID.

## Deployment

For Streamlit Community Cloud, choose `main.py`, add secrets in the host settings, and follow the same data-initialisation instructions. SQLite on Community Cloud can be ephemeral, so this project does not claim permanent cloud persistence. No deployment has been performed or verified.

## Limitations

Raw collision counts are not measures of risk because traffic exposure is not included. The app only uses publicly released, non-sensitive fields. The map caps displayed points for browser performance. AI responses are explanatory and must not be treated as verified facts beyond the displayed statistics.

## Generative AI acknowledgement

AI assistance was used to help draft code, tests and documentation. The student must review and understand every submitted line, explain it in the walkthrough, and amend this acknowledgement to comply with the module’s Amber GenAI rules.

## References

- [DfT road safety open data](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data)
- [pandas documentation](https://pandas.pydata.org/docs/)
- [Streamlit documentation](https://docs.streamlit.io/)
- [bcrypt package](https://pypi.org/project/bcrypt/)
