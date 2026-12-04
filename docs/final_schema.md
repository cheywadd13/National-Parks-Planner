# Final relational design — approved December 4, 2026

The live schema now has five serving tables and one compatibility view. See
current_schema.mmd and erd.svg. The earlier three-table snapshot remains in
historical reports. The final catalog is reports/final_release/audit/catalog.json.

| Object | Grain and keys | Purpose |
|---|---|---|
| parks_entity | PK park_code | One reporting unit; name and geographic point |
| states | PK state_code | Observed two-letter state/territory domain |
| park_state | PK (park_code,state_code); FKs to both parents | Many-to-many state membership |
| visitation | PK (park_code,year,month); FK park_code → parks_entity | Monthly recreation visits |
| weather | PK (park_code,year,month); FK park_code → parks_entity | Monthly point-based weather |
| parks (view) | Derived, no stored duplicate attributes | Reconstructs the original five columns for existing app queries |

Functional dependencies are park_code → name/coordinates and the whole
park/year/month key → each monthly fact. Neither fact table depends on the
other, so independent source coverage is preserved. Each membership row is one
atomic park-state relationship; the state list is calculated only for display.
Under the documented business semantics, the five serving tables meet 3NF.
The display view is not a stored relation that introduces update anomalies.

All PKs use PostgreSQL unique B-tree indexes. Monthly PKs already support
park-specific history and FK lookups. No redundant park_code-only indexes were
added. The small state domain can be scanned cheaply; a state-leading membership
index should be justified by workload measurement if this inventory grows.

Approved CHECK constraints reject impossible months/years, negative visits,
non-finite temperatures, negative/non-finite precipitation and snow, empty park
names and out-of-range coordinates. Missing numeric measures remain nullable by
design; missing is never silently interpreted as zero. Raw API payloads and
staging manifests belong in the reproducibility archive rather than the serving
schema. This simplifies demo queries but is a tradeoff versus in-database lineage.

The migration was first rehearsed on isolated copies and rolled back. The live
transaction then compared all three application-facing datasets with a saved
snapshot before commit. It preserved 63 reporting units, 15,876 weather records,
15,863 visitation records and 67 state memberships across 32 observed codes.
Source backup hashes and approval evidence are in reports/final_release/.
New objects retain SELECT access only for existing park readers; no new write
access was granted. The security-invoker view uses the caller's underlying rights.
The existing app login still has broader privileges than it needs; app reads use
read-only transactions, but a separately provisioned SELECT-only login remains a
deployment improvement, not a claim made by this release.

References: [PostgreSQL constraints](https://www.postgresql.org/docs/17/ddl-constraints.html),
[view security](https://www.postgresql.org/docs/17/sql-createview.html),
[conflict handling](https://www.postgresql.org/docs/17/sql-insert.html).
