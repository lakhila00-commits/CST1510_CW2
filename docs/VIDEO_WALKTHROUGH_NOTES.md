# 10-minute demonstration notes

Use these as prompts, not a script. Keep face and voice visible throughout and demonstrate the live application only after data has loaded.

| Time | Demonstrate and explain |
|---|---|
| 0:00-0:45 | Purpose, DfT 2025 source, Great Britain limitation and intended user. |
| 0:45-2:15 | Register, log in, filter dashboard, export data, make a private record, show map and AI unavailable behaviour. |
| 2:15-3:15 | `fetch_data.py`, `app_model/data_processor.py`: timeout/status checks, raw versus clean files, required fields, aliases and mappings. |
| 3:15-4:15 | `models.py`, `DataLoader`, `DataProcessor`, `CollisionAnalytics`: constructors/attributes/methods and why responsibilities are grouped. |
| 4:15-5:15 | `app_model/users.py`: bcrypt salt/hash/check, byte limit, no plain text, hashing versus encryption. |
| 5:15-6:15 | `schema.py`, `records.py`: primary/foreign keys, CRUD, placeholders, injection, `WHERE id AND user_id`. |
| 6:15-7:20 | `main.py`, `session.py`, `pages/1_Dashboard.py`: Streamlit reruns, session state and independent page guard. |
| 7:20-8:30 | `tests/`, `requirements.txt`, `.gitignore`, secrets example and ephemeral SQLite deployment limitation. |
| 8:30-10:00 | Explain the real 2025 header mismatch found during import (`collision_index`/`collision_severity`) and the alias fix. End with an improvement: a persistent managed database for cloud use. |

## Likely questions

- Why does the fatal KPI not equal deaths? It counts fatal collision events; casualties are a different measure.
- Why use placeholders? They bind values as data, so a username cannot become executable SQL.
- Why session state? Streamlit executes scripts again after widgets; it preserves the authenticated user between reruns.
- Why is AI optional? The verified dashboard should work without keys, network access or unverified generated claims.
- Make a live change: change the displayed collision page-size list in `pages/2_Collision_Data.py`, save, and show Streamlit reruns it.
