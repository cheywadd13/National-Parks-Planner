# Reproducible extraction, transformation and loading

Read etl_lineage.md for source collection, transformations, units and archives.
Staging remains immutable and content-addressed. The new src.etl.load module
adds an explicitly gated PostgreSQL load step; no app page invokes it.

## Read-only planning (default)

```powershell
python -m src.etl.load --staged PATH_TO_HASHED_STAGING_RUN
```

DATABASE_URL must be configured in the environment for CLI tools. The command
validates all staged files before connecting and reports new, unchanged,
conflicting and existing-only rows. Existing-only rows are always retained.
CSV float parsing uses round-trip precision so serialization does not create
false binary-float differences. Real source revisions remain conflicts.

## Approved loading only

```powershell
# Run only after explicit owner approval of the staged change plan.
python -m src.etl.load --staged PATH_TO_HASHED_STAGING_RUN --apply --approved
```

The flags document the operator's decision; they are not a substitute for access
control. Use an appropriate ingestion credential, not an app/anonymous key.
The loader locks the serving tables in a fixed order, then rereads current rows.
It aborts before any insert if an existing value conflicts. It inserts only new
keys in parent-before-child order with bound parameters and ON CONFLICT DO
NOTHING. A single transaction commits everything or rolls back on error. It has
no UPDATE, DELETE or schema-change path. Locks serialize competing loaders and
protect the comparison; they can briefly block other writers, so use an ingestion
window. Readers remain permitted. Lock and statement timeouts prevent indefinite
waiting. Existing PK/FK/domain constraints remain the persistence boundary.

It supports both the original schema and the approved normalized schema. In the
latter it inserts parks_entity and park_state rows, creating state domain entries
as needed, while the parks view retains existing analytical queries.

The older partial monthly weather export conflicts with live values. The loader
will reject it rather than replace correct existing weather. A full historical
rebuild cannot be claimed from that partial export. Original daily responses for
the entire series are unavailable; future extraction captures raw payloads.

## Verification

Unit tests cover malformed sources, duplicates, missing values, orphan codes,
fractional visits, changed existing values and zero-insert identical reruns.
Owner-approved PostgreSQL tests use session-local temporary fixtures, verify
initial insertion, repeat-run idempotency and conflict preservation, and roll
back. They never replace public observations. Migration rehearsal additionally
verified the loader against an isolated full normalized copy.

```powershell
python -m unittest discover -s tests -v
# Only after explicit approval for rollback-only temporary-table tests:
$env:RUN_APPROVED_TEMP_DB_TESTS='1'
python -m unittest discover -s tests -p test_loader.py -v
```

This provides executed loading evidence without reloading the live historical
dataset. Future corrections require a separate review policy; “upsert” must not
be used as a blanket authorization to overwrite observations.
