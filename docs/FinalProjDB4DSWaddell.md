# FinalProjDB4DSWaddell
## National Parks Explorer: a relational platform for historical travel planning

Waddell · solo project · Databases for Data Science · December 4, 2026

## 1. Purpose and database selection

National Parks Explorer helps travelers choose where and when to visit using
historical weather and recreation visitation. Users discover parks on a map,
read official-source guides, compare parks and adjust their weather/crowd balance.
The research questions are: Which months are historically quieter? Which months
fit preferred temperatures? What are the tradeoffs between weather and crowds?
Every recommendation traces to observations and explicit calculations, not a forecast.

Independent monthly facts share stable park identifiers. Composite keys,
foreign keys, transactions and exact joins suit a relational database better
than disconnected CSVs. Separate facts avoid repeating metadata and permit
weather and visitation coverage to differ. PostgreSQL supplies CTEs, ordered-set
aggregates, windows and EXPLAIN; Supabase hosts standard PostgreSQL for Python.

SQLite would simplify offline use but adds file-distribution and concurrent-write
constraints. MongoDB suits flexible API documents but moves more cross-source
integrity into code. BigQuery suits much larger analytical scans with a different
serving/cost model. SQL Server offers comparable relational tools in a different
deployment ecosystem. PostgreSQL fits this small, key-based, join-heavy workload.
The student reports the separate five-database comparison assignment submitted;
this release does not independently verify Canvas submissions.

## 2. Sources, transformation and reproducible loading

NPS metadata supplies codes, names, states and coordinates; NPS Visitor Use
Statistics supplies monthly recreation visits. Open-Meteo supplies daily mean
temperature, precipitation and snowfall at stored coordinates. Official NPS
pages additionally support park guides, credited imagery and reviewed activities.

Reviewed R/Colab sources establish original collection lineage. Reusable Python
captures raw bytes and manifests, standardizes identifiers, reshapes wide reports,
parses thousands-separated counts, and sums SEQU plus KICA visits into SEKI.
Weather processing averages daily mean temperature and sums precipitation/snow
only for complete months with correct units and unique dates. Conflicting keys,
invalid values and unmapped codes fail validation. Missing observations stay
missing; neither missing counts nor missing rainfall are converted to zero.

Staging is deterministic and content-addressed. The loader defaults to a
read-only plan; writes require explicit approval flags. It locks serving tables,
rejects existing-value conflicts before insertion, and loads missing keys in
parent-before-child order using bound INSERT ... ON CONFLICT DO NOTHING in a
single transaction. It never updates or deletes existing observations. Approved
temporary PostgreSQL tests demonstrated first-run insertion, zero-insert reruns
and conflict preservation, then rolled back. Tests also exercised the normalized
schema. No public historical data were reloaded to demonstrate idempotency.

The older local weather export contains only 4,536 months and differs from live
values. It is not a replacement for the complete database. Original daily payloads
for the entire collection were not retained, so complete historical replay cannot
be claimed. Future capture archives request metadata and raw responses.

## 3. Relational design and integrity

The final schema has five serving tables: parks_entity, states, park_state,
visitation and weather. parks_entity has PK park_code. park_state has composite
PK (park_code,state_code) and FKs to both parents. Each monthly fact has PK
(park_code,year,month) and a park FK. The full monthly key determines measures;
park_code determines park attributes. Under these semantics the serving tables
meet third normal form. Independent fact tables preserve unequal source coverage.

An earlier multi-state string was decomposed into 67 atomic memberships across
32 observed state/territory codes. The public.parks compatibility view reconstructs
the original five columns using string_agg, preserving application queries without
storing repeated memberships. The approved migration was rehearsed on isolated
copies and rolled back, then applied live only after full before/after row
comparisons and SQL smoke checks. All original park and historical data survived.

Validated CHECK constraints enforce month/year domains, nonnegative visits,
finite temperature, nonnegative finite precipitation/snow, nonempty names and
coordinate ranges. Measures remain nullable for missing source data. PK B-tree
indexes support park histories; redundant park_code-only indexes were avoided.
The ERD and final catalog document keys, relationships and actual constraints.

## 4. SQL, derived information and application architecture

Parameterized SQL answers substantive questions: full-key park histories;
least-crowded calendar months using RANK and seasonal-peak ratios; seasonal shares
from complete years; weather means/support counts; paired-year suitability with
CTEs and tie-aware ranks; expected-grid coverage gaps; annual change with LAG;
and SEKI reconciliation using bound JSON components. A separate catalog script
inspects trail coverage instead of assuming a trail table exists. Reviewed trails
currently reside in source-linked local JSON.

Data & methods executes live aggregate SQL on request. Each fact is grouped
independently before joining to twelve calendar months, preventing fan-out. It
returns mean temperature, mean monthly precipitation/snow totals, mean visits,
independent support counts and percentage of the peak monthly visitation mean.
Parameters are bound separately from SQL text. Means use available observations;
support counts expose differences in denominators.

Rankings use monthly medians of complete paired observations and at least three
years by default. Temperature comfort declines linearly outside the chosen
interval over 25 degrees C. Precipitation and snow penalties use 200 mm and 60 cm
scales. Weather combines temperature/precipitation/snow at 60/25/15, then the
default final score blends 65% weather and 35% avoiding crowds. Crowd position
uses average tied ranks among eligible months within the park. These are explicit
preference heuristics, not probabilities or validated safety thresholds.

Streamlit orchestrates the UI. database.py handles TLS, read-only repeatable-read
snapshots; analytics/recommendations/eda compute summaries; Plotly/PyDeck render
charts/maps; ETL and audits are separate CLI modules. Normal mode queries
Supabase with snapshots cached up to ten minutes and a refresh control. Optional
CSV mode is labeled; the Windows launcher clears that fixture setting. Connection
failures show recovery guidance instead of silently substituting exports.

## 5. Verified results and limitations

The post-migration live audit contains 63 park reporting records, 15,876 weather
rows and 15,863 visitation rows for 2005–2025. Keys are unique, foreign-key joins
reconcile and weather coverage is complete. Thirteen source-aligned visitation
months remain absent. All 252 SEKI monthly totals reconcile to the retained
component sums. The audit has 30 passes, two warnings and no failures. Warnings
concern visitation coverage and the older weather export; neither was silently repaired.

For Acadia, mean monthly visits are 246,019 and mean temperature is 7.9 degrees C.
At default preferences, June ranks first at 70.1/100 with 21 paired years.
Temperature/visitation Spearman correlation is 0.959; after calendar-month
demeaning it is 0.475 over 252 pairs. Shared seasonality affects the raw association;
neither coefficient proves causation. SQL means, seasonal totals, annual changes
and suitability reconcile with independent Python calculations.

The final suite has 74 passing tests with no failures/errors/skips, including live
Supabase checks and approved rollback-only loader tests. Provider tests were
mocked; this is not new proof of a paid LLM call. The optional travel assistant
is implemented but unnecessary for this database rubric. No predictive machine
learning or visitation forecasting is included.

Reporting records are not automatically distinct officially designated parks.
SEKI visitation combines two reporting units while weather represents one point.
Park-wide entries are not unique people or individual-trail crowds. One weather
point cannot capture elevation variation; monthly means hide daily extremes.
Reviewed trails are incomplete and alerts require current official information.
The app login has broader underlying privileges than needed: read-only transactions
limit accidental writes but do not replace a dedicated SELECT-only role. Future
work includes that role, full raw-data archives and database-resident lineage.

## 6. Reproducibility and submission

README.md provides secure setup, launch and test commands. final_schema.md and
etl_loading.md explain the final model and loader. reports/final_release contains
catalogs, source hashes, query results, migration comparisons and test summaries.
database_video_script.md supplies the timed database demonstration. Submit the
repository and video links through Canvas; localhost URLs are not remotely usable.
The project does not claim a guaranteed grade or submission already completed.

## Primary references

- [NPS visitation](https://irma.nps.gov/Stats/)
- [NPS API](https://www.nps.gov/subjects/developer/api-documentation.htm)
- [Open-Meteo historical API](https://open-meteo.com/en/docs/historical-weather-api)
- [PostgreSQL constraints](https://www.postgresql.org/docs/17/ddl-constraints.html)
- [PostgreSQL view security](https://www.postgresql.org/docs/17/sql-createview.html)
- [PostgreSQL insert and conflicts](https://www.postgresql.org/docs/17/sql-insert.html)
- [Supabase database overview](https://supabase.com/docs/guides/database/overview)
