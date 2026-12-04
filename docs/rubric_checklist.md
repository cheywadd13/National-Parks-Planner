# Final database rubric checklist - December 4, 2026

No grade is predicted. The supplied full rubric is the assessment reference.
Final evidence supersedes the retained November snapshot documents.

| Weight | Requirement | Evidence | Status / limitation |
|---|---|---|---|
| 30% | Relational 3NF and relationships | final_schema.md; current_schema.mmd; erd.svg; final catalog | Approved decomposition applied: five serving tables; state list only in display view |
| 30% | PKs, FKs, constraints, indexes | reports/final_release/audit/catalog.json; sql/migrations/ | Live catalog captured; validated domain checks and key indexes |
| 30% | Substantive joins, grouping, CTEs, windows | sql/01-10; SQL README; final audit result CSVs | Executed; tie-aware ranks, expected grid, seasonal shares and LAG |
| 30% | Performance/design tradeoffs | query_plans.json; final_schema.md; final report | Representative EXPLAIN ANALYZE retained; no claim of exhaustive benchmarking |
| 25% | At least two meaningful sources | NPS metadata/visitation + Open-Meteo; etl_lineage.md | Integrated by canonical park and month keys |
| 25% | Meaningful transformations | src/etl/transform.py; test_etl.py | Reshape, parsing, identity mapping, SEKI sums, complete-month aggregation |
| 25% | Repeatable extraction/staging/loading | pipeline.py; load.py; etl_loading.md; test_loader.py | Immutable staging; insert-only transactional loader; initial/repeat/conflict checks executed on PostgreSQL temporary fixtures |
| 25% | Raw provenance and historical reproducibility | manifests, raw hashes, original script review | Future capture reproducible; original full daily archive unavailable; partial weather export cannot recreate full live history |
| 20% | Correct derived results | final audit; test_database_evidence.py; test_monthly_sql.py | SQL/Python means, recommendation scores and counts reconcile |
| 20% | Duplicates, nulls, dates, FKs, join cardinality | reports/final_release/audit/data_quality_report.md | 30 PASS, 2 WARN, 0 FAIL; source-aligned gaps and old-export differences disclosed |
| 20% | SEKI reconciliation | final audit/08_seki_reconciliation.csv | 252 component totals match; single weather point disclosed |
| 15% | Useful polished live application | app.py; map/profiles/charts/rankings/compare/EDA; final screenshot | Live Supabase and SQL panel verified; explicit CSV mode; error recovery |
| 5% | Five-database comparison assignment | Separate student submission | Student reports already submitted; Canvas not independently verified |
| 5% | Written explanation and alternatives | FinalProjDB4DSWaddell.md/.pdf; schema/ETL/SQL docs | Final report includes architecture, methodology, findings and limitations |
| Submission | One final project URL by December 11 | SUBMISSION.md; README; repository | Final release prepared locally; upload requires final owner approval |
| Presentation | Video URL by December 8 for chosen video route | database_video_script.md | Narrated 8:39 evidence walkthrough and script prepared; review, link access and Canvas submission remain student actions |
| Administration | Earlier milestones/check-ins/group acknowledgment | Course portal | Student reports earlier assignments submitted; not verified here |

## Verification boundary

Final suite: 74 tests passed, zero failures/errors/skips. Live Supabase checks
ran; loader writes were approved, synthetic and rolled back. The separately
approved migration preserved all source observations. Provider tests in this
run used mocks; no new LLM-call claim is made. A dedicated SELECT-only app login
and Cloud deployment are future deployment improvements, not rubric prerequisites
for the guide's permitted locally runnable Python application.
