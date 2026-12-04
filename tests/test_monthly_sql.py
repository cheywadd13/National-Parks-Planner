"""SQL summary parameterization and live parity checks."""
import os
import unittest
from unittest.mock import MagicMock, patch

import numpy as np

from src.database import read_postgres, prepare, WEATHER, VISITS
from src.database_insights import monthly_sql_summary


class MonthlySQLTests(unittest.TestCase):
    def test_bound_parameters_and_timeout(self):
        cursor = MagicMock()
        cursor.fetchall.return_value = []
        cursor.description = []
        connection = MagicMock()
        connection.cursor.return_value.__enter__.return_value = cursor
        with patch("src.database_insights.open_readonly") as opened:
            opened.return_value.__enter__.return_value = connection
            malicious = "ZION'; DROP TABLE parks;--"
            monthly_sql_summary("unused", malicious, 2005, 2025)
        query, parameters = cursor.execute.call_args.args
        self.assertNotIn(malicious, query)
        self.assertEqual(parameters["park_code"], malicious)
        self.assertEqual(cursor.execute.call_args_list[0].args[0], "SET LOCAL statement_timeout = 15000")

    def test_invalid_year_range(self):
        with self.assertRaises(ValueError):
            monthly_sql_summary("unused", "ZION", 2025, 2005)

    @unittest.skipUnless(os.getenv("RUN_LIVE_DB_TESTS") == "1" and os.getenv("DATABASE_URL"),
                         "Live database credentials required")
    def test_live_sql_means_and_support_counts(self):
        dsn = os.environ["DATABASE_URL"]
        _, history, _, _ = prepare(read_postgres(dsn))
        for code, low, high in [("ZION",2005,2025),("SEKI",2020,2025),("ACAD",2005,2005)]:
            rows = history.loc[history.park_code.eq(code) & history.year.between(low, high)]
            result = monthly_sql_summary(dsn, code, low, high).set_index("month")
            expected = rows.groupby("month")[WEATHER+[VISITS]]
            self.assertEqual(len(result), 12)
            self.assertTrue(np.allclose(result[WEATHER+[VISITS]].astype(float),
                                        expected.mean().reindex(range(1,13)), equal_nan=True))
            for field, count in zip(WEATHER+[VISITS], ["temperature_years","precipitation_years",
                                                     "snowfall_years","visitation_years"]):
                self.assertEqual(result[count].tolist(), expected.count()[field].reindex(range(1,13),fill_value=0).tolist())
