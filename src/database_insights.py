"""Bounded, read-only SQL summaries for the database demonstration."""
from pathlib import Path

import pandas as pd

from .database import open_readonly

SQL_ROOT = Path(__file__).resolve().parents[1] / "sql"


def monthly_sql_summary(dsn, park_code, start_year, end_year):
    """Return twelve calendar-month means with independent support counts."""
    if not 1 <= int(start_year) <= int(end_year) <= 9999:
        raise ValueError("Choose an ordered, valid year range.")
    query = (SQL_ROOT / "10_monthly_dashboard.sql").read_text(encoding="utf-8")
    parameters = dict(park_code=park_code, start_year=int(start_year), end_year=int(end_year))
    with open_readonly(dsn) as connection, connection.cursor() as cursor:
        cursor.execute("SET LOCAL statement_timeout = 15000")
        cursor.execute(query, parameters)
        return pd.DataFrame(cursor.fetchall(), columns=[c.name for c in cursor.description])


def render_database_insights(dsn, code, years):
    """Keep SQL evidence separate from the existing median-based rankings."""
    import streamlit as st

    st.subheader("Live PostgreSQL · monthly results")
    st.caption("Arithmetic means calculated in PostgreSQL, in °C, mm, cm and recreation visits. "
               "Counts show observed years for each metric; missing values are not zero. "
               "Visit rankings elsewhere use paired-year medians and your preferences.")
    if not dsn:
        st.info("SQL results require a live database connection. This session uses local CSV mode.")
        return
    if st.button("Run live monthly SQL", key="run_monthly_sql"):
        try:
            result = monthly_sql_summary(dsn, code, *years)
        except Exception:
            st.error("The read-only SQL query could not complete. Check Supabase connectivity and retry.")
        else:
            st.success(f"Queried Supabase now · {code} · {years[0]}–{years[1]} · {len(result)} months")
            st.dataframe(result, hide_index=True, width="stretch", column_config={
                "park_code":"Park code", "park_name":"Park", "month":"Month",
                "avg_temp_c":st.column_config.NumberColumn("Mean temperature (°C)",format="%.1f"),
                "total_precip_mm":st.column_config.NumberColumn("Mean precipitation (mm)",format="%.1f"),
                "total_snowfall_cm":st.column_config.NumberColumn("Mean snowfall (cm)",format="%.1f"),
                "recreation_visits":st.column_config.NumberColumn("Mean monthly visits",format="%.0f"),
                "temperature_years":"Temperature years", "precipitation_years":"Precipitation years",
                "snowfall_years":"Snowfall years", "visitation_years":"Visitation years",
                "pct_of_peak_visitation":st.column_config.NumberColumn("% of peak monthly mean",format="%.1f"),
            })
            st.download_button("Download SQL results", result.to_csv(index=False),
                               f"{code}_monthly_sql.csv", "text/csv")
    with st.expander("View the parameterized SQL"):
        st.code((SQL_ROOT / "10_monthly_dashboard.sql").read_text(encoding="utf-8"), language="sql")
