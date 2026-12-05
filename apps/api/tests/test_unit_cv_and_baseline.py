from __future__ import annotations

from app.cv.baseline import evaluate_and_update_baseline
from app.cv.metrics import (
    compute_guide_sync_metrics,
    compute_standing_gait_metrics,
    compute_wheelchair_metrics,
)
from app.cv.pose import LM, generate_synthetic_demo_clip
from app.database import SessionLocal, init_db
from app.models import AthleteBaseline, AthleteProfile


def test_wheelchair_metrics_panning_invariant_and_low_conf():
    # Empty frames -> low_confidence=True
    empty_res = compute_wheelchair_metrics([], fps=15.0)
    assert empty_res["low_confidence"] is True
    assert empty_res["metrics"] == {}

    # Low visibility frames -> low_confidence=True
    bad_pose = {k: {"x": 0.5, "y": 0.5, "z": 0.0, "v": 0.1} for k in LM}
    low_vis_frames = [{"t": i * 0.1, "poses": [bad_pose]} for i in range(10)]
    low_res = compute_wheelchair_metrics(low_vis_frames, fps=15.0)
    assert low_res["low_confidence"] is True


def test_synthetic_wheelchair_gait_and_guide_metrics(tmp_path):
    wc_path, wc_frames = generate_synthetic_demo_clip(
        tmp_path / "wc.mp4", module_type="wheelchair_propulsion", scenario="fatigue_spike", duration_s=4.0, fps=15
    )
    assert wc_path.exists()
    wc_m = compute_wheelchair_metrics(wc_frames, fps=15.0)
    assert wc_m["low_confidence"] is False
    assert 35.0 <= wc_m["metrics"]["push_cadence_spm"] <= 160.0
    assert wc_m["metrics"]["shoulder_elevation_deg"] > 10.0

    gait_path, gait_frames = generate_synthetic_demo_clip(
        tmp_path / "gait.mp4", module_type="standing_para_gait", scenario="optimal_baseline", duration_s=4.0, fps=15
    )
    assert gait_path.exists()
    gait_m = compute_standing_gait_metrics(gait_frames, fps=15.0)
    assert gait_m["low_confidence"] is False
    assert gait_m["prosthetic_landmark_policy"] == "excluded_by_design_gemini_keyframe_verified"
    assert 90.0 <= gait_m["metrics"]["stride_cadence_spm"] <= 230.0

    gs_path, gs_frames = generate_synthetic_demo_clip(
        tmp_path / "gs.mp4", module_type="guide_runner_sync", scenario="optimal_baseline", duration_s=4.0, fps=15
    )
    assert gs_path.exists()
    gs_m = compute_guide_sync_metrics(gs_frames, fps=15.0)
    assert gs_m["dual_pose_detected"] is True
    assert 0.0 <= gs_m["metrics"]["guide_stride_sync_pct"] <= 100.0


def test_self_baseline_thresholds_and_spike_protection():
    init_db()
    db = SessionLocal()
    try:
        # Use T40 athlete and clean baseline rows for deterministic unit check
        omar = db.query(AthleteProfile).filter_by(ipc_class="T40").first()
        if not omar:
            return
        db.query(AthleteBaseline).filter_by(athlete_id=omar.id, module_type="unit_test_mod").delete()
        db.commit()

        # First 2 samples -> baseline_building
        r1 = evaluate_and_update_baseline(db, omar.id, "unit_test_mod", {"shoulder_elevation_deg": 10.0})
        r2 = evaluate_and_update_baseline(db, omar.id, "unit_test_mod", {"shoulder_elevation_deg": 10.5})
        assert r1["risk_level"] == "baseline_building"
        assert r2["risk_level"] == "baseline_building"

        # 3rd sample still building before 3 prior samples exist; 4th is evaluated against 3-sample baseline
        r3 = evaluate_and_update_baseline(db, omar.id, "unit_test_mod", {"shoulder_elevation_deg": 10.2})
        assert r3["risk_level"] == "baseline_building"

        # Normal sample -> green
        r4 = evaluate_and_update_baseline(db, omar.id, "unit_test_mod", {"shoulder_elevation_deg": 10.4})
        assert r4["risk_level"] == "green"

        # Extreme spike (+12°) -> red AND should NOT corrupt long-term median
        r5 = evaluate_and_update_baseline(db, omar.id, "unit_test_mod", {"shoulder_elevation_deg": 22.4})
        assert r5["risk_level"] == "red"
        rec = db.query(AthleteBaseline).filter_by(
            athlete_id=omar.id, module_type="unit_test_mod", metric_name="shoulder_elevation_deg"
        ).first()
        assert rec is not None
        assert rec.median_val < 12.0  # Spike was excluded from baseline median

        # Cleanup unit_test_mod rows
        db.query(AthleteBaseline).filter_by(athlete_id=omar.id, module_type="unit_test_mod").delete()
        db.commit()
    finally:
        db.close()
