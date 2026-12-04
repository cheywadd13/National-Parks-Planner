"""Insert-only PostgreSQL loading; default CLI operation is a read-only plan.

Existing observations are never updated/deleted. Conflicts abort the entire run.
Apply requires both --apply and --approved; approval is an operator decision.
"""
import argparse
import json
import os
import re
from pathlib import Path

import pandas as pd
from psycopg import sql

from ..database import COLUMNS, KEY, open_readonly
from .pipeline import plan_changes
from .transform import parks_from_metadata, visitation_from_nps, weather_from_monthly


def validated_frames(directory):
    """Revalidate staged files before any connection or write is attempted."""
    directory = Path(directory)
    raw = {name: pd.read_csv(directory / f"{name}_supabase.csv", float_precision="round_trip") for name in COLUMNS}
    for name, frame in raw.items():
        keys = ["park_code"] if name == "parks" else KEY
        if frame.duplicated(keys).any() or frame.isna().any().any():
            raise ValueError(f"Duplicate keys or missing values in {name}")
        if name != "parks" and not pd.to_numeric(frame.year).between(2005, 2025).all():
            raise ValueError(f"Unsupported year in {name}")
    frames = dict(parks=parks_from_metadata(raw["parks"]),
                  visitation=visitation_from_nps(raw["visitation"]),
                  weather=weather_from_monthly(raw["weather"]))
    frames["parks"]["state"] = frames["parks"]["state"].map(canonical_states)
    for name in ("visitation", "weather"):
        if not frames[name].park_code.isin(frames["parks"].park_code).all():
            raise ValueError(f"Unmapped park code in {name}")
    return frames


def canonical_states(value):
    codes = str(value).split(",")
    if not codes or any(not re.fullmatch(r"[A-Z]{2}", code.strip()) for code in codes):
        raise ValueError("Invalid state membership")
    return ",".join(sorted(set(code.strip() for code in codes)))


def read_current(cursor, schema):
    result = {}
    for table, columns in COLUMNS.items():
        cursor.execute(sql.SQL("SELECT {} FROM {}.{}").format(
            sql.SQL(",").join(map(sql.Identifier, columns)), sql.Identifier(schema), sql.Identifier(table)))
        result[table] = pd.DataFrame(cursor.fetchall(), columns=columns)
    result["parks"]["state"] = result["parks"]["state"].map(canonical_states)
    return result


def change_plan(frames, current):
    return {name: plan_changes(frames[name], current[name], ["park_code"] if name == "parks" else KEY)
            for name in COLUMNS}


def insert_rows(cursor, schema, table, columns, rows):
    query = sql.SQL("INSERT INTO {}.{} ({}) VALUES ({}) ON CONFLICT DO NOTHING").format(
        sql.Identifier(schema), sql.Identifier(table), sql.SQL(",").join(map(sql.Identifier, columns)),
        sql.SQL(",").join(sql.Placeholder() for _ in columns))
    inserted = 0
    for row in rows:
        cursor.execute(query, tuple(row))
        inserted += cursor.rowcount
    return inserted


def load_transaction(connection, frames, schema="public"):
    """Caller owns commit/rollback. Lock, compare, then insert only missing keys."""
    with connection.cursor() as cursor:
        cursor.execute("SET LOCAL statement_timeout = 60000")
        cursor.execute("SET LOCAL lock_timeout = 5000")
        cursor.execute("SELECT to_regclass(%s)", (f"{schema}.parks_entity",))
        normalized = cursor.fetchone()[0] is not None
        locked = ["parks_entity", "states", "park_state", "visitation", "weather"] if normalized else list(COLUMNS)
        cursor.execute(sql.SQL("LOCK TABLE {} IN SHARE ROW EXCLUSIVE MODE").format(
            sql.SQL(",").join(sql.SQL("{}.{}").format(sql.Identifier(schema), sql.Identifier(t)) for t in locked)))
        current = read_current(cursor, schema)
        plan = change_plan(frames, current)
        if any(p["conflicting_existing_rows"] for p in plan.values()):
            raise ValueError("Conflicting existing observations: no rows were loaded")
        counts = {}
        for name in COLUMNS:
            keys = ["park_code"] if name == "parks" else KEY
            incoming = frames[name].set_index(keys)
            missing = incoming.index.difference(current[name].set_index(keys).index)
            new = incoming.loc[missing].reset_index()[COLUMNS[name]]
            if name == "parks" and normalized:
                cols = [c for c in COLUMNS[name] if c != "state"]
                counts[name] = insert_rows(cursor, schema, "parks_entity", cols, new[cols].itertuples(index=False, name=None))
                for row in new.itertuples(index=False):
                    for state in row.state.split(","):
                        insert_rows(cursor, schema, "states", ["state_code"], [(state,)])
                        insert_rows(cursor, schema, "park_state", ["park_code","state_code"], [(row.park_code,state)])
            else:
                counts[name] = insert_rows(cursor, schema, name, COLUMNS[name], new.itertuples(index=False, name=None))
            if counts[name] != plan[name]["new_rows"]:
                raise ValueError("Unexpected skipped insert: entire load must roll back")
        return {"inserted": counts, "plan": plan}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--approved", action="store_true", help="Use only after explicit owner approval")
    args = parser.parse_args()
    frames = validated_frames(args.staged)
    dsn = os.environ["DATABASE_URL"]
    if not args.apply:
        with open_readonly(dsn) as connection, connection.cursor() as cursor:
            print(json.dumps({"mode":"read-only plan", "changes":change_plan(frames,read_current(cursor,"public"))}))
        return
    if not args.approved:
        parser.error("Database writes require explicit owner approval and --approved")
    import psycopg
    with psycopg.connect(dsn, sslmode="require", connect_timeout=10) as connection:
        result = load_transaction(connection, frames)
    print(json.dumps({"mode":"approved insert-only load", **result}))


if __name__ == "__main__":
    main()
