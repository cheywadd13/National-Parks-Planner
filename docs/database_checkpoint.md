# Working application checkpoint — December 4, 2026

> This records the earlier checkpoint. The subsequently approved 3NF migration
> and final 74-test verification are documented in final_schema.md and
> reports/final_release/. The earlier state-membership gap described below is resolved.

## Inspection and gap analysis

The existing application was retained. Its normal loader executes SELECTs against
the three Supabase PostgreSQL source tables using TLS, read-only transactions and
repeatable-read isolation. Streamlit caches that snapshot for up to ten minutes.
The sidebar refresh clears it. Optional CSV mode is explicit and labeled;
the demo launcher now clears PARKS_CSV_DIR to prevent an inherited test setting.

Existing features include the interactive map, park guides, historical charts,
comparison, preference rankings, EDA and optional travel assistant. The existing
SQL collection demonstrates joins, CTEs, window functions and median-based
recommendations. Previously, most dashboard summaries were calculated in pandas
after live retrieval. A new Data & methods panel executes bound monthly aggregate
SQL directly, showing all twelve months, independent metric support counts and
visitation relative to the park's peak monthly mean. It runs only on user request
and does not substitute local data on failure.

## Restored live verification

The unchanged Supabase connection worked after the project became healthy.
Fresh read-only queries returned 63 parks, 15,876 weather rows and 15,863
visitation rows. All 65 tests passed with no skips, failures or errors, including
live SQL means/support counts, SQL/Python recommendation parity and app navigation
without CSV fallback. The full audit returned 30 PASS, two WARN and zero FAIL.
Warnings concern the 13 source-aligned visitation gaps and differences between
an older retained weather export and the current live series. No values were replaced.

The browser successfully ran the monthly SQL panel for ACAD, 2005–2025,
and displayed twelve derived rows. Evidence is in
reports/checkpoint_2026_12_04/restored_tests.json and restored_audit/.
Earlier failed-connection evidence is retained as historical context.
No database records, schema or credentials were changed.

## Database design

See schema_review.md and current_schema.mmd for the retained catalog review and
ERD. Monthly facts have composite (park_code, year, month) keys and park foreign
keys. Aggregate each source independently or join on all three key columns;
joining just on park_code creates fan-out. sql/10_monthly_dashboard.sql groups
facts independently, then joins to a twelve-month calendar and park metadata.
NULL observations remain missing; support counts become zero where absent.
AVG monthly precipitation/snow is the average of monthly totals, not a daily mean.

The monthly relations satisfy intended 3NF dependencies. Multi-state strings in
parks.state prevent certification of the whole model as strict 3NF under state
membership semantics. Normalized state membership, domain checks and a dedicated
SELECT-only role remain proposals requiring owner approval. Existing read-only
transactions do not remove the login's underlying write privileges.

Recommendations retain paired-year medians and existing weather/crowd weights;
they are intentionally distinct from arithmetic monthly means. Existing live
SQL/Python recommendation parity tests remain in test_database_evidence.py.
New tests check bound parameters, year validation and live aggregate/count parity.

## Professor demonstration

1. Install Python and run `python -m pip install -r requirements.txt` in the project.
2. Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml and securely
   configure DATABASE_URL from the active Supabase project. Never commit it.
3. Double-click Start Planner.cmd on Windows, or run
   `python -m streamlit run app.py`. Keep the terminal open.
4. Verify the live Supabase sidebar label. Click Refresh live data.
5. Show map selection and historical charts. Change the historical year range.
6. Open Data & methods, choose a park, and click Run live monthly SQL.
   Explain observed-year counts, missing values and relative peak visitation.
7. Show Visit rankings and change weather/crowd weights. Explain why its medians
   differ from arithmetic means. Show Compare and the EDA correlation caveat.

A local URL is only reachable on the demonstration computer. A repository URL
provides source and setup instructions; it is not itself a hosted Streamlit app.
The live-query and derived-results behavior has now been verified. Demonstrate it
to the professor before marking the checkpoint Done.
