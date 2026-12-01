"""Strict, source-month-local R3 candidate decisions over eligible rows."""

from decimal import Decimal

import duckdb

from flowcast.preprocessing.inputs import FINANCIAL_FIELDS, IDENTITY_FIELDS


def reconcile(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """Create candidate groups and retained R3 rows. Baseline remains eligible."""
    identity = ", ".join(IDENTITY_FIELDS)
    complete_identity = " AND ".join(f"{name} IS NOT NULL" for name in IDENTITY_FIELDS)
    scales = {}
    for name in FINANCIAL_FIELDS:
        values = [
            Decimal(r[0])
            for r in con.execute(
                f"SELECT DISTINCT {name}::VARCHAR FROM eligible "
                f"WHERE {name} IS NOT NULL AND isfinite({name})"
            ).fetchall()
        ]
        scale = max((max(0, -v.as_tuple().exponent) for v in values), default=2)
        digits = max((max(1, v.adjusted() + 1) for v in values), default=1)
        if scale + digits > 37:
            raise ValueError(f"{name}: monetary precision exceeds supported decimal range")
        scales[name] = scale
    financial = ", ".join(
        f"count({name}) = 2 AND bool_and(isfinite({name})) "
        f"AND abs(sum(try_cast({name}::VARCHAR AS DECIMAL(38,{scales[name]})))) "
        f"< 0.01::DECIMAL(38,2) AS {name}_balanced"
        for name in FINANCIAL_FIELDS
    )
    balanced = " AND ".join(f"{name}_balanced" for name in FINANCIAL_FIELDS)
    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE reversal_groups AS
        SELECT {identity}, count(*) AS records,
            count(*) FILTER (WHERE fare_amount > 0) AS positives,
            count(*) FILTER (WHERE fare_amount < 0) AS negatives,
            count(passenger_count) = 2 AND count(DISTINCT passenger_count) = 1
                AS passengers_match,
            count(payment_type) = 2 AND count(DISTINCT payment_type) = 1
                AS payments_match,
            {financial}
        FROM eligible WHERE {complete_identity}
        GROUP BY {identity}
        HAVING count(*) > 1
    """)
    con.execute(f"""
        CREATE OR REPLACE TEMP VIEW r3_groups AS
        SELECT *, records = 2 AND positives = 1 AND negatives = 1
            AND passengers_match AND payments_match AND {balanced} AS accepted
        FROM reversal_groups
    """)
    con.execute(f"""
        CREATE OR REPLACE TEMP VIEW reconciled AS
        SELECT e.*, coalesce(g.accepted AND e.fare_amount < 0, false) AS r3_excluded
        FROM eligible e LEFT JOIN r3_groups g USING ({identity})
    """)
    counts = con.execute("""
        SELECT count(*), count(*) FILTER (WHERE positives > 0 AND negatives > 0),
               count(*) FILTER (WHERE accepted) FROM r3_groups
    """).fetchone()
    return dict(
        zip(("repeated_groups", "mixed_sign_groups", "accepted_pairs"), counts, strict=True)
    )
