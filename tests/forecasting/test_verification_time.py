import duckdb
import pandas as pd


def test_sql_elapsed_history_age_is_utc_across_european_dst():
    # This pair crosses Europe's transition while New York remains on summer time.
    origin = pd.Timestamp("2025-11-01T23:00Z")
    history = origin - pd.Timedelta(hours=167)
    with duckdb.connect() as con:
        con.execute("SET TimeZone='UTC'")
        assert (
            con.execute(
                "SELECT date_diff('hour',?::TIMESTAMPTZ,?::TIMESTAMPTZ)", [history, origin]
            ).fetchone()[0]
            == 167
        )
