from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from app.ai.gemini_client import translate_scout_nl_query
from app.load.acwr import clip_freshness, compute_session_load, evaluate_athlete_load
from app.models import FormClip, SessionAttendance, TrainingSession
from app.schemas.privacy import AchievementOut, ScoutPassportView
from app.services.pdf_export import render_passport_pdf


def test_compute_session_load_upper_and_lower():
    upper = compute_session_load("upper_limb", duration_min=60, distance_m=2400, intensity_rpe=8)
    lower = compute_session_load("lower_limb", duration_min=45, distance_m=1800, intensity_rpe=7)
    assert upper > 0 and lower > 0
    # RPE clamping check (max 10)
    clamped = compute_session_load("lower_limb", duration_min=30, distance_m=1000, intensity_rpe=99)
    normal_max = compute_session_load("lower_limb", duration_min=30, distance_m=1000, intensity_rpe=10)
    assert clamped == normal_max


def test_clip_freshness_14_day_decay():
    assert clip_freshness(None)["status"] == "no_clip"

    now = datetime.now(UTC)
    fresh_clip = FormClip(athlete_id=1, module_type="wheelchair_propulsion", recorded_at=now - timedelta(days=3))
    f_res = clip_freshness(fresh_clip, now=now)
    assert f_res["status"] == "fresh"
    assert f_res["freshness_weight"] > 0.7

    old_clip = FormClip(athlete_id=1, module_type="wheelchair_propulsion", recorded_at=now - timedelta(days=20))
    o_res = clip_freshness(old_clip, now=now)
    assert o_res["status"] == "outdated"
    assert o_res["freshness_weight"] < 0.4


def test_evaluate_athlete_load_zones():
    today = date.today()
    # Steady 3 prior weeks (~400/week), then huge acute week spike (~1000) -> RED
    rows = []
    for d in (24, 21, 17, 14, 10, 7):
        s = TrainingSession(
            coach_id=1,
            title="Steady",
            event_group="T54",
            limb_load_type="upper_limb",
            session_date=today - timedelta(days=d),
            duration_min=40,
            distance_m=1600,
            intensity_rpe=5,
            computed_load=200.0,
        )
        rows.append((SessionAttendance(session_id=1, athlete_id=1, attended=True, coach_confirmed=True), s))

    for d in (3, 1):
        s = TrainingSession(
            coach_id=1,
            title="Heavy",
            event_group="T54",
            limb_load_type="upper_limb",
            session_date=today - timedelta(days=d),
            duration_min=60,
            distance_m=3000,
            intensity_rpe=9,
            computed_load=600.0,
        )
        rows.append((SessionAttendance(session_id=1, athlete_id=1, attended=True, coach_confirmed=True), s))

    res = evaluate_athlete_load(rows, "upper_limb", latest_clip=None, reference_date=today)
    assert res["load_zone"] == "red"
    assert res["acwr"] > 1.5
    assert res["wow_change_pct"] >= 30.0


def test_nl_search_en_and_ar_filters():
    f_en, _ = translate_scout_nl_query("verified T54 400m under 52s")
    assert f_en.get("ipc_class") == "T54"
    assert f_en.get("event") == "400m"
    assert f_en.get("max_seconds") == 52.0
    assert f_en.get("verified_only") is True

    f_ar, _ = translate_scout_nl_query("متسابقي كراسي متحركة T54 موثق")
    assert f_ar.get("ipc_class") == "T54"
    assert f_ar.get("verified_only") is True
    assert "event" not in f_ar or f_ar["event"] in {"100m", "200m", "400m", "800m", "1500m"}


def test_render_passport_pdf_clean():
    passport = ScoutPassportView(
        athlete_id=1,
        full_name="Test Para Athlete",
        full_name_ar="رياضي تجريبي",
        country="Kuwait",
        affiliation="KCST",
        affiliation_ar="كلية الكويت",
        ipc_class="T54",
        disability_category="wheelchair_racing",
        primary_events=["400m"],
        bio_en="Demo bio",
        bio_ar="نبذة",
        is_demo_data=True,
        form_consistency_score=91.0,
        coach_confirmed_sessions_30d=12,
        achievements=[
            AchievementOut(
                id=1,
                event_name="400m",
                ipc_class="T54",
                result_value="50.84s",
                result_seconds=50.84,
                competition_name="National Para Meet",
                achieved_date=date.today(),
                proof_reference="sheet.pdf",
                verification_tier="coach_verified",
                is_pb=True,
            )
        ],
        ai_scout_summary_en="Verified T54 400m athlete.",
        ai_scout_summary_ar="رياضي فئة T54 موثق.",
    )
    pdf = render_passport_pdf(passport)
    assert pdf.startswith(b"%PDF-")
    assert len(pdf) > 1200
