# CST1510 CW2 development checklist

| Requirement | Implementation | Verification/status |
|---|---|---|
| Week 8 external data | `fetch_data.py`, `DataLoader`, `DataProcessor`, cleaned export | Automated processor and failed-request tests |
| Official data | DfT final 2025 collision CSV; coded values mapped from DfT data guide | URL and guide verified on GOV.UK, 16 Dec 2026 |
| Dataset approval | DfT STATS19 is outside the Week 8 suggested examples | **Outstanding: ask tutor for approval** |
| Week 9 auth | `AuthService`, bcrypt salt/hash/check | User tests |
| Week 10 database/CRUD | SQLite schema, parameterised SQL, owner-scoped notes and collision working copies | CRUD, ownership and rollback tests |
| Week 11 Streamlit | Protected pages, filters, charts, map, export | Local Streamlit launch verified |
| Week 12 AI | Grounded context, optional secrets, error handling/mocking | AI tests |
| Test evidence | 23 observed automated tests after final run | `docs/TESTING_EVIDENCE.md` |
| Report/video | Draft and speaking notes | Personal reflections and screenshots remain student input |

## Data transformation record

Raw downloads remain under `DATA/collisions_2025_raw.csv`; cleaning writes a separate `collisions_2025_clean.csv`. The processor normalises identifiers before duplicate detection, rejects invalid IDs, dates, severity codes, negative values and out-of-range coordinates, maps public DfT codes, and records each removal count in the import report.

## GenAI boundary

This project was created with AI-assisted planning, code drafting, testing guidance and documentation support. Before submission, the student must review every file, understand it, state this assistance honestly in the report, and comply with any tutor-specific Amber-rule restrictions.
