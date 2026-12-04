# FinalProjDB4DSWaddell - final submission

**National Parks Explorer | Databases for Data Science | Waddell (solo)**

Repository URL: https://github.com/cheywadd13/National-Parks-Planner

## Read first

- [Final written report (PDF)](docs/FinalProjDB4DSWaddell.pdf)
- [Editable report text](docs/FinalProjDB4DSWaddell.md)
- [Rubric checklist](docs/rubric_checklist.md)
- [Final relational schema and tradeoffs](docs/final_schema.md)
- [Entity-relationship diagram](docs/erd.svg)
- [SQL collection and interpretation](sql/README.md)
- [ETL lineage](docs/etl_lineage.md) and [safe loading instructions](docs/etl_loading.md)
- [Final test summary](reports/final_release/tests.json)
- [Data-quality results](reports/final_release/audit/data_quality_report.md)
- [Database video/demo script](docs/database_video_script.md)
- [Database narrated walkthrough (MP4)](presentations/FinalProjDB4DSWaddell_Walkthrough.mp4)
- [Video credits and captions](presentations/Database_Walkthrough_README.md)

## Run the application

Install Python 3.11, create a virtual environment, install requirements.txt,
and configure DATABASE_URL securely in .streamlit/secrets.toml or the environment.
Run `python -m streamlit run app.py`, or double-click Start Planner.cmd on Windows.
The app reads the live Supabase parks view and monthly fact tables. The launcher's
CSV override is disabled. Optional NPS/OpenAI keys are unnecessary for the database
demonstration. The instructor needs a securely supplied working database credential;
never place it in GitHub, a report, the recording or Canvas public comments.
A deployed app is optional under the supplied guide; no Cloud deployment is claimed.

## Demo sequence

Explore map -> select park -> change historical years -> Data & methods ->
Run live monthly SQL -> inspect means/counts -> Visit rankings -> adjust weather
and crowd preferences -> Compare -> review the quality report and ERD.

## Final checks and remaining submission actions

All 74 tests passed, including live database checks and approved rollback-only
loader tests. The 3NF migration preserved every original source observation.
The audit has 30 passes, two disclosed warnings and no failures.
The owner reports earlier assignments, including database comparison, submitted.

The final code, report and evidence are ready locally. After owner approval,
upload this release to the existing repository. Review the completed narrated
walkthrough, host it with professor-accessible permissions, test its link, and
submit the video URL and final project URL in their respective Canvas assignments.
The MP4 is a labeled evidence walkthrough, not a continuous live recording.
This repository does not claim the video has already been submitted to Canvas.
Earlier Programming course files are retained as separate deliverables.
