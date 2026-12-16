# UK Road Safety Intelligence Hub - Technical Report Draft

**Student name / ID / programme:** [Complete personally before submission]  
**Repository:** https://github.com/lakhila00-commits/CST1510_CW2  
**Deployed app:** Not deployed

## 1. Introduction

UK Road Safety Intelligence Hub is a Python and Streamlit application for authenticated exploration of road collision records. It was designed for a user who needs to inspect patterns in reported collisions, rather than treating a spreadsheet as a static data source. The interface provides filters, charts, a map, data export and private, user-created safety notes. These features help a user investigate a question such as whether recorded collision counts vary by month, severity, weather condition or speed limit.

The application uses the Department for Transport (DfT) STATS19 road safety open data. The selected source is the final validated 2025 collision dataset, downloaded from the DfT road safety open data page. It contains police-reported personal-injury collisions on public roads in Great Britain. This scope is important: it does not cover Northern Ireland or every road incident. The data guide states that the published fields are coded, so the program translates documented codes before showing them to users. The data is available under the Open Government Licence v3.0.

This report explains the connected program design; the README is the separate installation and user guide. [Add your personal reason for choosing this topic here.]

## 2. Software Design and Implementation

The project is deliberately split into small modules so each class has one responsibility. `fetch_data.py` downloads raw source data. `DataLoader` reads the source, while `DataProcessor` validates, cleans and maps it. `DatabaseManager` provides configured SQLite connections. `AuthService` handles registration and verification, and `UserRecordService` manages private records. This separation avoids one long file containing web requests, SQL, authentication and user interface code, and makes individual behaviours testable.

### 2.1 Program Flow (Diagram)

```text
DfT CSV -> fetch_data.py -> DataLoader/DataProcessor -> cleaned CSV + SQLite collisions
Browser -> main.py -> AuthService -> session state -> protected Streamlit pages
Protected pages -> analytics/data-access/records services -> SQLite -> charts, map, tables
```

When a user opens the app, `main.py` initialises the schema and session state. Registration hashes a password before inserting it. Login verifies the stored hash, then places a small user dictionary in `st.session_state`. Every protected page calls `require_login()` independently. The dashboard reads collisions into pandas, applies user-selected filters and calculates measures through `CollisionAnalytics`.

### 2.2 Data Input and Processing

`fetch_data.py` requests the official 2025 CSV with a 60-second timeout, checks the HTTP status via `raise_for_status()`, streams it to a temporary file and only renames it after a non-empty download. This avoids presenting a partial file as valid data. The raw file remains separate from `collisions_2025_clean.csv`.

`DataProcessor` requires the dashboard fields, removes duplicate collision identifiers, converts dates/times and numeric columns, removes records without a valid date or severity, and reports each removal. During real import, the 2025 source used `collision_index` and `collision_severity`; aliases normalise those current names to the application contract. The verified import loaded 101,525 rows from 1 January to 31 December 2025, with two rows lacking map coordinates. Category mappings include severity, weather, road surface, light and urban/rural codes. Reproducibility comes from the fixed source URL, documented transformations and repeatable import command.

### 2.3 Database and CRUD Operations

| Table | Purpose | Key columns |
|---|---|---|
| `users` | Login accounts | `id` PK, `username` UNIQUE, `password_hash` |
| `collisions` | Imported public DfT collision records | `collision_id` PK, date, severity, coordinates |
| `user_records` | Private safety notes | `id` PK, `user_id` FK, title, severity |
| `user_collision_records` | Private editable collision working copies | `id` PK, `user_id` FK, collision fields |

SQLite is initialised idempotently with `CREATE TABLE IF NOT EXISTS`. The collision import uses a staging table and transaction before updating official data. A user can select an official collision and create a private editable copy in `user_collision_records`; this does not modify the public source table. CRUD uses parameterised SQL: `?` placeholders bind inputs as values rather than adding them to executable SQL. The update and delete statements use `WHERE id = ? AND user_id = ?`; therefore an authenticated user cannot alter another user’s notes or working copies. Foreign keys are enabled for each connection.

### 2.4 Web Interface with Streamlit

Streamlit reruns a page script after widget interaction. `st.session_state` is therefore needed to remember whether a person has logged in and which user owns the current session. Hiding navigation alone would not protect a page, so every page independently calls `require_login()` and stops if no session exists. The dashboard provides filters for date, severity, speed, weather, road surface, light and area; filtered KPIs and all charts use the same dataframe. The explorer supports search, limited display and CSV download. Record management provides clear confirmation before deletion.

### 2.5 Data Analysis and Visualisation

The dashboard calculates total reported collisions, total casualties, fatal collision events, serious collision events and mean casualties per collision. It distinguishes fatal collision events from people killed. Monthly trend, severity, speed, weather, hour and urban/rural charts help describe patterns in the selected data. The map validates approximate Great Britain coordinate bounds, removes missing coordinates and caps points for performance. All labels explain that collision counts alone do not measure risk because traffic volume or other exposure data is absent. [Insert a genuine dashboard screenshot and caption here.]

### 2.6 Security

Passwords are hashed, not encrypted: hashing is a one-way verifier, whereas encrypted data is intended to be recovered. `bcrypt.gensalt()` generates a random salt so identical passwords do not have matching stored hashes. `bcrypt.hashpw()` stores a salted hash; `bcrypt.checkpw()` hashes the login attempt with the stored salt and verifies it. Plain passwords are never stored or logged. The code rejects over-72-byte bcrypt input and applies server-side username and length checks. API keys are optional and are retrieved from Streamlit secrets or environment variables, never hardcoded. The AI helper receives only computed public-data statistics, not passwords or private notes.

### 2.7 Testing and Quality Assurance

Testing uses pytest with a temporary SQLite database for each fixture, protecting real downloaded data and accounts. The current suite has 22 observed passing tests. It covers valid and invalid registration, hashed passwords, duplicate usernames, correct and incorrect login, SQL-injection-shaped input, private-note CRUD, ownership controls and invalid updates. This checks that direct function calls cannot bypass the same rules shown in the interface.

Data-processing tests use small pandas fixtures to check required fields, coded mappings, blank IDs, duplicate IDs after whitespace normalisation, bad severity codes, negative values, empty files and alias conflicts. A mocked HTTP request tests safe download failure. Analytics tests cover normal filters, explicitly empty selections and an empty-data average of zero rather than `NaN`. AI tests use fake clients to verify both a known response and a provider failure without network access or a real API key. Import tests verify repeat imports do not duplicate data and a failed import keeps the previous valid official table. Full expected and actual results are in `docs/TESTING_EVIDENCE.md`.

### 2.8 Deployment and Reliability

First-run initialisation creates tables, checks whether collisions exist, and downloads, validates and imports official data only when needed. Later reruns see the populated table and skip work. Connections enable foreign keys, commit on success, roll back exceptions and close reliably. Imports use staging and a transaction so an invalid source does not remove a valid collision table or private user records. Streamlit Community Cloud has not been deployed or verified. Its SQLite storage may be ephemeral, so a managed database would be required for durable production accounts. [Add a live URL only after personally deploying and testing it.]

## 3. Reflection and Conclusion

### 3.1 What I Learned

[Write in your own voice. Suggested evidence: explain one lesson from adapting the 2025 header names, one from secure bcrypt login, and one from testing a temporary SQLite database.]

### 3.2 Challenges

One observed technical issue was that the final 2025 DfT CSV used `collision_index` and `collision_severity`, while the initial importer expected older names. I inspected the downloaded headers, added explicit aliases and reran the import successfully. [Add a second challenge you personally experienced and how you resolved it.]

### 3.3 Future Improvements

A production deployment should use a managed database because Community Cloud SQLite storage may be ephemeral. A future version could add casualty-level analysis, geographic aggregation such as local-authority summaries, and accessibility review with real user feedback. These would improve durability, analytical depth and usability without weakening the core verified-data approach.

### 3.4 Conclusion

The project connects official DfT data ingestion, secure authentication, SQLite CRUD and protected visual exploration in a single beginner-explainable Python application. Automated tests provide evidence for the critical security and processing paths, while the user interface remains usable without an AI key. [Replace this concluding sentence with your own final reflection before submission.]

## 4. Use of Generative AI

AI assistance was used to help draft implementation ideas, code, automated tests and documentation. The source code and report draft must be reviewed, understood and amended by the student. [Confirm here, in your own words, that you can explain all submitted code and that use complies with the Amber rule and any tutor instructions.]

## References

- Department for Transport (2026) *Road safety open data*. https://www.gov.uk/government/statistical-data-sets/road-safety-open-data.
- Python Software Foundation (2026) *sqlite3 documentation*. https://docs.python.org/3/library/sqlite3.html.
- Streamlit (2026) *Streamlit documentation*. https://docs.streamlit.io/.
- pyca/bcrypt (2026) *bcrypt documentation*. https://pypi.org/project/bcrypt/.
