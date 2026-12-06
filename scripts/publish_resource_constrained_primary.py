"""Publish the fixed windowed R02 prefix; never relabel the original run Completed."""

import hashlib
import json

from flowcast_app.operations import scopes
from flowcast_app.operations.events import DAY, HOUR, instant, stamp
from verify_resource_constrained_experiment import (
    ROOT,
    open_run,
    publications,
    reconstructed_snapshots,
    summary,
)

RUN = "4462215a1cc94d7f810a00546142bb5c"
EVIDENCE = ROOT / "data/processed/phase06c-resource-constrained-v1"


def main():
    db, path = open_run(RUN)
    try:
        info = dict(db.execute("SELECT * FROM state").fetchone())
        cfg = json.loads(info["config"])
        assert info["state"] == "paused" and info["reason"] == "bounded_scope_complete"
        assert info["clock"] == scopes.HARD_STOP and info["phase"] == 3
        assert cfg["end"] == instant("2026-03-01T05Z")
        assert db.execute("SELECT count(*) FROM snapshots").fetchone()[0] == 355
        assert db.execute("SELECT count(*) FROM jobs").fetchone()[0] == 1420
        assert db.execute("SELECT count(*) FROM predictions").fetchone()[0] == 840285
        assert not db.execute("SELECT 1 FROM jobs WHERE state!='completed' LIMIT 1").fetchone()
        assert not db.execute(
            "SELECT 1 FROM snapshots WHERE origin>=? LIMIT 1", [scopes.HARD_STOP - HOUR]
        ).fetchone()
        primary = db.execute(
            "SELECT count(*) FROM snapshots WHERE origin<?", [scopes.PRIMARY_END - HOUR]
        ).fetchone()[0]
        assert primary == 336
        windows = []
        keep = {
            "current",
            "reference",
            "distance",
            "unadjusted_mae",
            "paired_final_common",
            "empirical_coverage",
            "mean_width",
            "pinball",
            "crossing_populations",
            "macro",
            "support",
            "support_id",
            "reason",
            "level",
            "reference_identity",
            "threshold",
            "calendar_coverage",
            "missing_fraction",
            "interval_available",
            "scored",
            "scheduled",
            "retention",
            "prediction_availability",
            "clipping",
            "failure_fraction",
            "zero_fraction",
            "rates",
            "finite",
            "missing",
            "common_cell_weight",
            "common_cells",
            "excluded_cells",
            "matched",
            "otherwise_scoreable",
            "absolute_increase",
            "relative_increase",
            "relative_undefined_reason",
            "coverage_decrease",
            "interval_availability_fraction",
            "metrics",
        }
        for end in range(scopes.FINAL_END, instant("2026-02-15T00Z") + DAY, DAY):
            window = db.execute(
                "SELECT identity,revision,start,end,cutoff,final,checksum FROM windows "
                "WHERE end=? ORDER BY revision DESC LIMIT 1",
                [end],
            ).fetchone()
            assert window is not None
            assert window["start"] == end - 7 * DAY
            if end == scopes.FINAL_END:
                assert window["final"] and window["cutoff"] == scopes.HARD_STOP
            else:
                assert not window["final"]
            monitors = []
            for row in db.execute(
                "SELECT m.* FROM monitor_evidence m WHERE m.end=? AND m.cohort NOT LIKE 'zone:%' "
                "AND m.revision=(SELECT max(n.revision) FROM monitor_evidence n "
                "WHERE n.identity=m.identity) ORDER BY family,sentinel,model,horizon,cohort",
                [end],
            ):
                payload = json.loads(row["payload"])
                assert row["final"] == window["final"]
                monitors.append(
                    {
                        "identity": row["identity"],
                        "revision": row["revision"],
                        "cutoff": row["cutoff"],
                        "final": bool(row["final"]),
                        "family": row["family"],
                        "sentinel": row["sentinel"],
                        "model": row["model"],
                        "horizon": row["horizon"],
                        "cohort": row["cohort"],
                        "checksum": row["checksum"],
                        "values": {k: v for k, v in payload.items() if k in keep},
                    }
                )
            supported = {
                m["family"]
                for m in monitors
                if m["cohort"] == "all"
                and m["values"].get("reason") is None
                and m["values"].get("support", {}).get("supported")
            }
            assert supported == {"feature", "prediction", "error", "coverage"}, (
                stamp(end),
                supported,
            )
            windows.append({"window": dict(window), "monitoring": monitors})
        assert len(windows) == 7
        state = summary(db)
        proof = publications(db)
        resource = [x for x in state["alerts"] if x["family"] == "resource"]
        body = {
            "version": "phase06-R02-P14-windowed-v1",
            "protocol": scopes.PROTOCOL,
            "primary_windowed_evaluation_complete": True,
            "original_28day_run_complete": False,
            "original_run": RUN,
            "original_configuration": cfg,
            "original_state": info["state"],
            "original_checkpoint": {"clock": stamp(info["clock"]), "phase": info["phase"]},
            "original_completed_origins": 355,
            "original_deferred_origins": 317,
            "primary_period": ["2026-02-01T05:00:00Z", "2026-02-15T05:00:00Z"],
            "primary_origins": 336,
            "auxiliary_origins": 19,
            "primary_prediction_rows": 795312,
            "auxiliary_prediction_rows": 44973,
            "maturation_cutoff": stamp(scopes.HARD_STOP),
            "final_complete_seven_day_window_end": stamp(scopes.FINAL_END),
            "eligible_daily_windows": windows,
            "operational_summary": state,
            "publication_hashes_verified": proof,
            "reconstructed_original_information_sets": reconstructed_snapshots(db, "primary"),
            "reference_protocol": json.loads(
                db.execute("SELECT payload FROM monitor_protocol").fetchone()[0]
            ),
            "resource_alert_history": resource,
            "right_censoring": (
                "E10..E15 provisional; latest target outcomes and whole-prefix7day drain deferred, "
                "retained for possible original-run continuation"
            ),
            "claims": (
                "exposed historical operational observations;7 overlapping daily opportunities "
                "are not independent detector trials"
            ),
            "limitations": (
                "No full-month completion, fresh independent forecast evaluation, "
                "causal drift or production reliability claim"
            ),
            "source_database_bytes": path.stat().st_size,
        }
    finally:
        db.close()
    with path.open("rb") as f:
        body["source_database_sha256"] = hashlib.file_digest(f, "sha256").hexdigest()
    target = EVIDENCE / "R02-P14-windowed-publication.json"
    with target.open("x", encoding="utf-8") as f:
        json.dump(body, f, indent=2)
    print(
        json.dumps(
            {
                "publication": str(target),
                "eligible_windows": 7,
                "original_state": "paused",
                "verified_jobs": proof,
            }
        )
    )


if __name__ == "__main__":
    main()
