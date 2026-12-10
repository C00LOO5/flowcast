from datetime import UTC, datetime
from fractions import Fraction

import pytest

from flowcast.decision.contracts import Epoch, Forecast, Outcome, Provenance
from flowcast.decision.settings import derive


@pytest.fixture
def context():
    provenance = Provenance("synthetic", "a" * 64)
    epoch = Epoch(datetime(2025, 11, 3, 4, tzinfo=UTC), "original-2025-jan-aug")
    reference = derive([4.0, 0.0] + [0.0] * 261, epoch.version, provenance)
    values = (Fraction(1, 4), Fraction(7, 2)) + (Fraction(),) * 261
    forecasts = {
        s: Forecast(
            epoch, s, values, provenance, (("synthetic",),) * 263 if s.startswith("U01") else ()
        )
        for s in ("B05", "ML03", "U01-q10", "U01-q50", "U01-q90")
    }
    outcome = Outcome(epoch, (1, 4) + (0,) * 261, (True,) * 263, (False,) * 263, provenance)
    return reference, epoch, forecasts, outcome
