import pandas as pd
)


df = load_site_data(str(tmp_path))
assert set(df["site"].unique()) == {"a.com", "b.org"}
assert len(df) == 3
assert pd.api.types.is_datetime64_any_dtype(df["date"]) # normalized




def test_compute_kpis_monthly(tmp_path: Path):
# Build a minimal DataFrame similar to load_site_data output
df = pd.DataFrame(
[
{
"site": "a.com", "date": pd.Timestamp("2025-08-01"),
"sessions": 10, "users": 8, "pageviews": 25, "bounce_rate": 0.5,
"avg_session_duration": 60, "clicks": 5, "impressions": 100,
},
{
"site": "a.com", "date": pd.Timestamp("2025-08-02"),
"sessions": 20, "users": 15, "pageviews": 50, "bounce_rate": 0.4,
"avg_session_duration": 70, "clicks": 7, "impressions": 140,
},
{
"site": "b.org", "date": pd.Timestamp("2025-08-01"),
"sessions": 5, "users": 5, "pageviews": 10, "bounce_rate": 0.6,
"avg_session_duration": 30, "clicks": 2, "impressions": 50,
},
]
)


kpis = compute_kpis(df, freq="M")


# Check totals for a.com in August 2025
row = kpis[(kpis["site"] == "a.com")].iloc[0]
assert row["sessions"] == 30
assert row["pageviews"] == 75
assert pytest.approx(row["ctr"], rel=1e-3) == (12 / 240)
assert pytest.approx(row["pages_per_session"], rel=1e-3) == (75 / 30)




def test_rank_sites_by_sessions():
kpis = pd.DataFrame(
[
{"site": "a.com", "period_start": pd.Timestamp("2025-08-01"), "period_end": pd.Timestamp("2025-08-31"), "sessions": 100},
{"site": "b.org", "period_start": pd.Timestamp("2025-08-01"), "period_end": pd.Timestamp("2025-08-31"), "sessions": 50},
{"site": "c.net", "period_start": pd.Timestamp("2025-07-01"), "period_end": pd.Timestamp("2025-07-31"), "sessions": 200},
{"site": "c.net", "period_start": pd.Timestamp("2025-08-01"), "period_end": pd.Timestamp("2025-08-31"), "sessions": 75},
]
)


ranked = rank_sites(kpis.assign(users=0, pageviews=0, clicks=0, impressions=0, ctr=0, pages_per_session=0, avg_session_duration=0, bounce_rate=0), metric="sessions")
assert list(ranked["site"]) == ["a.com", "c.net", "b.org"]
assert list(ranked["sessions"]) == [100, 75, 50]
