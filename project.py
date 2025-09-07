import argparse
from pathlib import Path
import pandas as pd
from tabulate import tabulate
import os

# -----------------------------
# Required functions (same level as main)
# -----------------------------

def load_site_data(data_dir):
    if not os.path.exists(data_dir):
        raise FileNotFoundError(f"Data directory not found: {data_dir}")

    frames = []

    # Define required columns as a list (for indexing)
    required_cols = [
        "date", "site", "sessions", "pageviews", "users",
        "avg_session_duration", "bounce_rate", "clicks", "impressions"
    ]

    for filename in os.listdir(data_dir):
        if filename.endswith(".csv"):
            path = os.path.join(data_dir, filename)
            df = pd.read_csv(path)

            # Check missing columns using sets
            missing = set(required_cols) - set(df.columns)
            if missing:
                raise ValueError(f"{filename} is missing required columns: {sorted(missing)}")

            # Keep only required columns in the right order
            frames.append(df[required_cols])

    if not frames:
        raise ValueError("No CSV files found in the data directory")

    return pd.concat(frames, ignore_index=True)


def compute_kpis(df: pd.DataFrame, freq: str = "M") -> pd.DataFrame:
    """
    Aggregate raw daily data into KPI summaries per site and period.
    """
    if df.empty:
        return df

    d = df.copy()
    d["date"] = pd.to_datetime(d["date"])  # ensure proper datetime
    d = d.dropna(subset=["date"]).set_index("date")

    # Define aggregations
    agg_map = {
        "sessions": "sum",
        "users": "sum",
        "pageviews": "sum",
        "clicks": "sum",
        "impressions": "sum",
        "bounce_rate": "mean",
        "avg_session_duration": "mean",
    }

    grouped = (
        d.groupby([pd.Grouper(freq=freq), "site"]).agg(agg_map).reset_index()
    )

    # Compute derived metrics
    grouped["ctr"] = (grouped["clicks"] / grouped["impressions"]).fillna(0.0)
    grouped["pages_per_session"] = (
        grouped["pageviews"] / grouped["sessions"]
    ).fillna(0.0)

    # Period bounds
    grouped = grouped.rename(columns={"date": "period_start"})
    grouped["period_end"] = (
        (grouped["period_start"] + pd.tseries.frequencies.to_offset(freq)) - pd.Timedelta(days=1)
    )

    # Reorder columns
    cols = [
        "site", "period_start", "period_end", "sessions", "users",
        "pageviews", "clicks", "impressions", "ctr", "pages_per_session",
        "avg_session_duration", "bounce_rate",
    ]
    return grouped[cols]


def rank_sites(kpis: pd.DataFrame, metric: str, latest_only: bool = True) -> pd.DataFrame:
    """
    Rank sites by a chosen metric.
    """
    if metric not in kpis.columns:
        raise KeyError(f"Unknown metric '{metric}'. Available: {list(kpis.columns)}")

    d = kpis.copy()

    if latest_only:
        d = d.sort_values(["site", "period_start"]).groupby("site").tail(1)

    d = d.sort_values(metric, ascending=False).reset_index(drop=True)
    d.insert(0, "rank", range(1, len(d) + 1))

    return d[["rank", "site", metric, "period_start", "period_end"]]


def format_dashboard(kpis: pd.DataFrame, metric: str, top_n: int = 10) -> str:
    """
    Create a human-readable dashboard table (as a string).
    """
    ranked = rank_sites(kpis, metric=metric, latest_only=True).head(top_n)
    table = tabulate(
        ranked,
        headers="keys",
        tablefmt="github",
        showindex=False,
        floatfmt={metric: ".2f"},
    )
    return table


# -----------------------------
# CLI / main
# -----------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Compare performance across WordPress sites with Site Kit exports",
    )
    parser.add_argument(
        "--data-dir",
        default="data",
        help="Directory containing per-site CSV exports (default: ./data)",
    )
    parser.add_argument(
        "--freq",
        default="M",
        choices=["W", "M", "Q"],
        help="Aggregation frequency: W (weekly), M (monthly), Q (quarterly)",
    )
    parser.add_argument(
        "--metric",
        default="sessions",
        choices=[
            "sessions", "users", "pageviews", "clicks",
            "impressions", "ctr", "pages_per_session",
        ],
        help="Metric to rank sites by (latest period)",
    )
    parser.add_argument(
        "--top-n", type=int, default=10, help="Number of top sites to display"
    )

    args = parser.parse_args()

    df = load_site_data(args.data_dir)
    kpis = compute_kpis(df, freq=args.freq)

    print("\n=== Multi-Site Dashboard ===")
    print(f"Aggregation: {args.freq}  |  Ranking by: {args.metric}  |  Top {args.top_n}")
    print(format_dashboard(kpis, metric=args.metric, top_n=args.top_n))

    # Also save a CSV snapshot
    out_path = Path(args.data_dir) / "kpi_snapshot.csv"
    kpis.to_csv(out_path, index=False)
    print(f"\nSaved KPI snapshot -> {out_path.resolve()}")


if __name__ == "__main__":
    main()
