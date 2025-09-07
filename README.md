Multi-Site WordPress Analytics Dashboard
Video Demo: https://youtu.be/mwIFnHwQw4w
Description:

This project is my final submission for CS50P. It implements a command-line analytics dashboard for comparing performance across multiple WordPress websites that use Google’s Site Kit plugin. Site Kit allows site owners to export traffic and engagement metrics from Google Analytics and Google Search Console. However, it can be difficult to see all sites side-by-side and spot which ones are performing best.

The purpose of this tool is to solve that gap: it takes in CSV exports from multiple WordPress sites, consolidates them, computes key performance indicators (KPIs), and generates a ranking dashboard. The results are shown in the terminal as a formatted table, and also saved as a CSV snapshot for further analysis.

Project Overview

The program supports aggregating data by week, month, or quarter, and allows ranking sites based on different metrics such as sessions, users, pageviews, clicks, impressions, CTR, or pages per session.

The workflow is:

Place your CSV files (one per site) into a data/ directory.

Run the program with optional arguments for frequency, metric, and top-N ranking.

View the dashboard printed to the console.

Retrieve a CSV snapshot (kpi_snapshot.csv) saved into the data directory.

Files

project.py
This is the main script containing all functionality. It includes:

load_site_data(data_dir): Loads all CSVs from a directory, checks required columns, and concatenates them into a single DataFrame.

compute_kpis(df, freq): Aggregates daily metrics into weekly/monthly/quarterly KPIs. Also computes derived fields like CTR, pages per session, and period bounds.

rank_sites(kpis, metric, latest_only): Ranks websites according to a chosen metric. By default, ranking is based on the most recent time period.

format_dashboard(kpis, metric, top_n): Produces a neatly formatted, human-readable summary table using the tabulate library.

main(): Handles command-line arguments and orchestrates the workflow.

data/
A folder that should contain one or more CSV exports from Google Site Kit. Each file must contain the following columns:

date, site, sessions, pageviews, users, avg_session_duration,
bounce_rate, clicks, impressions


This consistent schema ensures the program can merge and analyze all sites.

README.md
The documentation file (this one), explaining the project’s purpose, design, and usage.

Design Choices

CSV schema enforcement: I chose to enforce required columns strictly. This prevents silent errors if a file is incomplete or mislabeled. However, this does mean each CSV must include all required fields. A possible future improvement would be auto-filling missing columns with defaults.

Tabulate output: Instead of raw DataFrame printing, I used the tabulate package to make results more readable, with GitHub-style tables. This makes it feel like a proper dashboard even though it’s in the terminal.

Aggregation frequency: I allowed weekly, monthly, and quarterly aggregation (--freq W/M/Q) because site owners may care about trends on different time scales.

Ranking flexibility: The --metric flag lets users focus on whichever KPI matters most to them, whether it’s engagement (sessions), growth (users), or acquisition (clicks/impressions).

CSV snapshot output: Saving a snapshot to kpi_snapshot.csv was a deliberate design choice, so users can import the data into Excel, Google Sheets, or visualization tools like Tableau or Looker Studio.

Example Usage

Run with defaults (monthly aggregation, rank by sessions):

python project.py


Rank top 5 sites by click-through rate (weekly):

python project.py --freq W --metric ctr --top-n 5

Conclusion

This project demonstrates how Python can be used to automate repetitive business reporting tasks, especially for digital marketing and SEO professionals managing multiple WordPress websites. It integrates concepts from the CS50P course including:

File I/O and error handling

Pandas DataFrame operations

Command-line interfaces with argparse

Data validation and aggregation

Clear project documentation

By building this tool, I deepened my understanding of Python, data analysis workflows, and practical software design trade-offs.
