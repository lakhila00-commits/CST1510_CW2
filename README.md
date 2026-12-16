# UK Road Safety Intelligence Hub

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

Run tests without downloading data:

```bash
python -m pytest -v
```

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
