from dataclasses import replace

import pytest
from flowcast_app.operations import experiment_policy
from flowcast_app.operations.events import HOUR, deliveries, instant
from flowcast_app.operations.state import Store, Workspace
from test_operational_events import observation
from test_operational_runner import runner


@pytest.mark.parametrize("name", experiment_policy.SCENARIOS)
def test_fixed_case_identity_scope_and_conservative_storage(name):
    case = experiment_policy.Case(name)
    assert case.config.end - case.config.start == 12 * HOUR
    assert case.config.horizons == (1, 3) and case.config.uncertainty
    assert case.config.seed == 6004
    assert case.storage.database == (2 if name in ("C12", "F07") else 2.5) * 1024**3
    assert case.storage.aggregate == 20 * 1024**3
    assert case.identity != experiment_policy.Case("C12").identity or name == "C12"


def test_changed_drop_parameters_are_versioned_and_legacy_events_unchanged():
    outage = experiment_policy.Case("F03")
    selected = experiment_policy.Case("F04")
    o = observation("2026-02-10T08Z")
    assert outage.deliveries(o) == []
    assert len(deliveries(o, outage.config)) == 1
    assert len(outage.deliveries(replace(o, start=instant("2026-02-10T10Z")))) == 1
    for zone in (1, 161, 263):
        assert selected.deliveries(observation("2026-02-10T10Z", zone=zone)) == []
        assert len(selected.deliveries(observation("2026-02-10T13Z", zone=zone))) == 1
    assert len(selected.deliveries(observation("2026-02-10T11Z", zone=2))) == 1
    control = experiment_policy.Case("C12")
    a = control.deliveries(o)[0]
    assert a.observation == o and a.expected_checksum == o.checksum
    assert a.arrival == o.start + HOUR
    assert a.identity != deliveries(o, control.config)[0].identity
    assert control.deliveries(o) == control.deliveries(o)
    with pytest.raises(ValueError):
        experiment_policy.Case("arbitrary")


def test_operator_case_metadata_survives_reopen_and_binds_expected_anchors(tmp_path):
    with Workspace(tmp_path) as host:
        r = runner(host)
        case = experiment_policy.Case("C12")
        with pytest.raises(ValueError, match="configuration"):
            r.create(replace(case.config, seed=6005), case=case)
        db = r.create(case.config, case=case)
        assert experiment_policy.load(db) == case
        assert r.expected_anchors(db)["event_policy"] == case.identity
        run = db.info()["run"]
        db.close()
        db = Store(host.root / run / "run.sqlite")
        assert experiment_policy.load(db) == case
        db.db.execute("UPDATE event_policy_v1 SET checksum='bad'")
        with pytest.raises(ValueError, match="mismatch"):
            r.run(db)
        db.db.execute("DELETE FROM event_policy_v1")
        with pytest.raises(ValueError, match="Missing"):
            experiment_policy.load(db)
        db.close()
