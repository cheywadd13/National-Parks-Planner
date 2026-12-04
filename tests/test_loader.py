"""Insert-only loading guardrails and opt-in rollback-only PostgreSQL proof."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

import pandas as pd

from src.database import COLUMNS
from src.etl.load import canonical_states, validated_frames, load_transaction


def fixtures():
    return {
        "parks":pd.DataFrame([["TEST","Test park","CA,NV",36.,-115.]], columns=COLUMNS["parks"]),
        "visitation":pd.DataFrame([["TEST",2025,1,100]], columns=COLUMNS["visitation"]),
        "weather":pd.DataFrame([["TEST",2025,1,15.,2.,0.]],columns=COLUMNS["weather"]),
    }


class LoaderTests(unittest.TestCase):
    def test_float_serialization_does_not_create_false_conflicts(self):
        with TemporaryDirectory() as directory:
            frames=fixtures();frames["weather"].loc[0,"avg_temp_c"]=0.30000000000000004
            for name,df in frames.items(): df.to_csv(Path(directory)/f"{name}_supabase.csv",index=False)
            restored=validated_frames(directory)
            self.assertEqual(restored["weather"].avg_temp_c.iloc[0].hex(),frames["weather"].avg_temp_c.iloc[0].hex())

    def test_canonical_memberships(self):
        self.assertEqual(canonical_states("NV,CA,NV"),"CA,NV")
        for value in ["CA,,NV","A1","California",""]:
            with self.assertRaises(ValueError): canonical_states(value)

    def test_duplicate_and_bad_source_files_rejected(self):
        for scenario in ["valid","duplicate","null","orphan","fractional","year"]:
            with self.subTest(scenario=scenario), TemporaryDirectory() as directory:
                frames=fixtures()
                if scenario=="duplicate": frames["visitation"]=pd.concat([frames["visitation"]]*2)
                if scenario=="null": frames["weather"].loc[0,"avg_temp_c"]=None
                if scenario=="orphan": frames["weather"].loc[0,"park_code"]="NOPE"
                if scenario=="fractional":
                    frames["visitation"]["recreation_visits"]=frames["visitation"]["recreation_visits"].astype(float)
                    frames["visitation"].loc[0,"recreation_visits"]=1.5
                if scenario=="year": frames["visitation"].loc[0,"year"]=2026
                for name,df in frames.items(): df.to_csv(Path(directory)/f"{name}_supabase.csv",index=False)
                if scenario=="valid": self.assertEqual(len(validated_frames(directory)["parks"]),1)
                else:
                    with self.assertRaises(ValueError): validated_frames(directory)

    def test_conflict_prevents_every_insert(self):
        current=fixtures(); incoming=fixtures();incoming["weather"].loc[0,"avg_temp_c"]=20.
        connection=MagicMock();cursor=connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value=(None,)
        with patch("src.etl.load.read_current",return_value=current), patch("src.etl.load.insert_rows") as insert:
            with self.assertRaises(ValueError): load_transaction(connection,incoming)
            insert.assert_not_called()

    def test_identical_rerun_has_zero_rows_to_insert(self):
        connection=MagicMock();cursor=connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value=(None,)
        with patch("src.etl.load.read_current",return_value=fixtures()), patch("src.etl.load.insert_rows",return_value=0) as insert:
            result=load_transaction(connection,fixtures())
            self.assertEqual(sum(result["inserted"].values()),0)
            self.assertTrue(all(list(call.args[4])==[] for call in insert.call_args_list))


@unittest.skipUnless(os.getenv("RUN_APPROVED_TEMP_DB_TESTS")=="1", "Explicit approval required for rollback-only temporary-table writes")
class ApprovedTemporaryLoaderTests(unittest.TestCase):
    def test_postgres_normalized_insert_and_rerun(self):
        import psycopg
        with psycopg.connect(os.environ["DATABASE_URL"],sslmode="require") as connection:
            try:
                with connection.cursor() as cursor:
                    cursor.execute("CREATE TEMP TABLE parks_entity (park_code varchar PRIMARY KEY,park_name text,latitude float8,longitude float8)")
                    cursor.execute("CREATE TEMP TABLE states (state_code varchar PRIMARY KEY)")
                    cursor.execute("CREATE TEMP TABLE park_state (park_code varchar REFERENCES pg_temp.parks_entity,state_code varchar REFERENCES pg_temp.states,PRIMARY KEY(park_code,state_code))")
                    cursor.execute("CREATE TEMP VIEW parks AS SELECT p.park_code,p.park_name,string_agg(s.state_code,',' ORDER BY s.state_code) AS state,p.latitude,p.longitude FROM pg_temp.parks_entity p JOIN pg_temp.park_state s USING(park_code) GROUP BY p.park_code")
                    cursor.execute("CREATE TEMP TABLE visitation (park_code varchar REFERENCES pg_temp.parks_entity,year int,month int,recreation_visits int,PRIMARY KEY(park_code,year,month))")
                    cursor.execute("CREATE TEMP TABLE weather (park_code varchar REFERENCES pg_temp.parks_entity,year int,month int,avg_temp_c float8,total_precip_mm float8,total_snowfall_cm float8,PRIMARY KEY(park_code,year,month))")
                first=load_transaction(connection,fixtures(),"pg_temp")
                second=load_transaction(connection,fixtures(),"pg_temp")
                self.assertEqual(first["inserted"],{"parks":1,"visitation":1,"weather":1})
                self.assertEqual(sum(second["inserted"].values()),0)
                with connection.cursor() as cursor:
                    cursor.execute("SELECT state FROM pg_temp.parks")
                    self.assertEqual(cursor.fetchone()[0],"CA,NV")
            finally:
                connection.rollback()

    def test_postgres_repeat_and_conflict_rollback(self):
        import psycopg
        with psycopg.connect(os.environ["DATABASE_URL"],sslmode="require") as connection:
            try:
                with connection.cursor() as cursor:
                    cursor.execute("CREATE TEMP TABLE parks (park_code varchar PRIMARY KEY,park_name text,state text,latitude float8,longitude float8)")
                    cursor.execute("CREATE TEMP TABLE visitation (park_code varchar REFERENCES pg_temp.parks,year int,month int,recreation_visits int,PRIMARY KEY(park_code,year,month))")
                    cursor.execute("CREATE TEMP TABLE weather (park_code varchar REFERENCES pg_temp.parks,year int,month int,avg_temp_c float8,total_precip_mm float8,total_snowfall_cm float8,PRIMARY KEY(park_code,year,month))")
                first=load_transaction(connection,fixtures(),"pg_temp")
                second=load_transaction(connection,fixtures(),"pg_temp")
                self.assertEqual(first["inserted"],{"parks":1,"visitation":1,"weather":1})
                self.assertEqual(sum(second["inserted"].values()),0)
                changed=fixtures();changed["visitation"].loc[0,"recreation_visits"]=999
                with self.assertRaises(ValueError): load_transaction(connection,changed,"pg_temp")
                with connection.cursor() as cursor:
                    cursor.execute("SELECT recreation_visits FROM pg_temp.visitation")
                    self.assertEqual(cursor.fetchone()[0],100)
            finally:
                connection.rollback()
