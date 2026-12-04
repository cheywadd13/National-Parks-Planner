# Databases final presentation — FinalProjDB4DSWaddell

Database course only. Target 9–10 minutes. The supplied guide gives December 8
for a video URL and December 11 for the final project URL. No final video has been
recorded continuously. A separate labeled narrated evidence walkthrough is now
included under presentations/; Canvas submission remains the student's action.
Earlier assignment submissions are reported
by the student and were not checked in Canvas.

## Before recording

Start the application, verify live Supabase status and press Refresh live data.
Close secrets files, API-key setup panels and unrelated windows. Use readable
browser zoom and hide notifications. Record only the app, repository and ERD.
Keep the launcher terminal open. A local 127.0.0.1 URL is not remotely accessible.
Test the final video link in a signed-out browser and submit it in Canvas.

| Time | Show | Narration |
|---|---|---|
| 0:00–0:45 | Explore map | “National Parks Explorer helps a traveler decide where and when to visit using historical weather and recreation visitation. It covers 63 reporting records, including combined Sequoia and Kings Canyon.” |
| 0:45–1:45 | docs/erd.svg | “Five normalized serving tables separate parks, states, park-state membership and two monthly facts. Composite keys prevent duplicate park-year-month records; foreign keys maintain identity. The parks view reconstructs display state lists without duplicating stored memberships.” |
| 1:45–2:45 | ETL lineage and loader evidence | “NPS metadata and monthly visitation are integrated with Open-Meteo weather. We standardize park codes, reshape reports, combine SEQU and KICA visits, and aggregate daily weather only when a full month is present. Staging is content-addressed. An approved insert-only loader inserts missing keys, aborts on conflicts, and never updates or deletes existing observations.” |
| 2:45–4:15 | Data & methods → Run live monthly SQL | “This button executes a bound read-only PostgreSQL query now. Each fact is aggregated independently before joining, preventing fan-out. These are means of observed monthly values; precipitation and snow are means of monthly totals. Support counts explain how many years contribute.” |
| 4:15–5:30 | Visit rankings; adjust preferences | “The ranking uses paired-year medians rather than these means. Temperature comfort, precipitation and snowfall form a weather score, combined with within-park crowd position using these adjustable weights. It is a transparent planning index, not a prediction or safety assessment.” |
| 5:30–6:30 | Compare two parks | “The user can compare weather and visitation patterns using the same selected historical period. Visits measure entries, not unique people; park-wide visits are only a proxy for trail crowding.” |
| 6:30–7:30 | Final quality report | “The live audit found no duplicate keys, orphan facts or invalid values. All 252 SEKI months reconcile to the retained component totals. Thirteen visitation gaps remain missing rather than being filled with zeros. Older local weather exports differ from the full live database and are not silently used.” |
| 7:30–8:30 | SQL files and tests | “CTEs, ordered-set aggregates and window functions answer real seasonal questions. Independent Python calculations verify SQL means, recommendation scores, seasonal totals and annual changes. Loader repeat/conflict tests use temporary PostgreSQL tables and roll back.” |
| 8:30–9:30 | Report limitations and repository | “PostgreSQL fits the key-based joins and integrity rules. Supabase provides hosting while preserving standard PostgreSQL. Tradeoffs include one weather point per park, incomplete trail coverage, historical source revisions and a future dedicated read-only login. The repository contains source, setup, SQL, tests and the written explanation.” |

Read the final test count from reports/final_release/tests.json before recording;
do not quote an older count or describe mocks as live provider calls. The optional
LLM is outside the database rubric and can be left out of this demonstration.
If a live query fails, show the recovery guidance and retry; do not substitute
CSV mode and call it live. Use a backup screen recording only if labeled as such.
