# KinetiQ Para

![ATSN'26 6th Place — Top 8 Finalist](https://img.shields.io/badge/ATSN'26_GenAI_Competition-6th_Place_%7C_Top_8_Finalist-1B365D?style=for-the-badge)
![WCAG AAA](https://img.shields.io/badge/Accessibility-WCAG_AAA-0D7377?style=for-the-badge)
![Bilingual EN/AR RTL](https://img.shields.io/badge/Language-English_%26_Arabic_RTL-2B6CB0?style=for-the-badge)

**Assistive GenAI Biomechanics, Load Safety & Verified Passport for Para-Track Athletes**

> **Team KinetiQ Para** — **6th Place, Top 8 Finalist** at the **ATSN'26 Generative AI Competition** (*3rd International Conference and Forum on Assistive Technologies for Special Needs*, 13–14 December 2026, Kuwait College of Science and Technology, Kuwait).  
> Backed by **United Nations Kuwait**, **UNESCO**, **ALECSO**, **Ministry of Social Affairs (Kuwait)**, **KCST**, **Université Évry Paris-Saclay**, and **Mada Assistive Technology Center** · Certificate ID: `ATSN26-GAI-006`

---

## Overview

KinetiQ Para is a WCAG AAA-accessible, bilingual (**English & Arabic RTL**) assistive AI platform designed for Para-track athletes and coaches who lack specialist biomechanists or motion-capture labs—covering:

- **Wheelchair Racers (`IPC T51–T54`)** — Upper-body push-rim propulsion analysis & shoulder/wrist overuse prevention.
- **Standing, Prosthetic & Short-Stature Para-Runners (`T35–T47`, `T61–T64`)** — Impairment-aware self-baseline gait tracking without able-bodied bias (excludes unreliable carbon-fiber blade landmarks by design).
- **Visually Impaired Runners (`T11–T13`)** — Voice-first English & Arabic TTS coaching and dual-pose guide-runner synchronization.

## Core Pillars

1. **Adaptive Form Check (`MediaPipe Pose` + `Gemini Multimodal Vision`):** 10–15s side-view smartphone clip analysis with deterministic vector-geometry kinematics, **Median/MAD personal self-baseline drift** (requiring ≥ 3 clips, zero able-bodied norms), and plain-language spoken coaching cues in English and Modern Standard Arabic.
2. **Para Session Load Guard:** Zero daily athlete check-ins; coach-logged squad sessions track separate upper-limb and lower-limb **Acute-to-Chronic Workload Ratios (ACWR)** with 14-day clip freshness decay.
3. **Accessible Coach & Athlete Readiness Dashboard:** WCAG AAA high-contrast mode, resizable typography (`90%–140%`), keyboard navigation, Arabic RTL mirroring, ARIA live announcements, and built-in TTS Voice Guide.
4. **Verified Para-Athlete Passport:** IPC-class-indexed, shareable portfolio with **3-tier verification** (`Self-Reported`, `Coach-Verified`, `Organizer-Verified`), **strict 2-layer privacy** (injury/load alerts are structurally excluded from Scout APIs and PDF exports), bilingual natural-language Scout search, and accessible PDF export.

## Screenshots

| Adaptive Form Check (EN) | Arabic RTL + High Contrast | Verified Scout Passport |
| :---: | :---: | :---: |
| ![Athlete T54 Form Check](docs/screenshots/02_athlete_t54_form_check.png) | ![Arabic RTL High Contrast](docs/screenshots/03_arabic_rtl_high_contrast.png) | ![Scout Verified Passport](docs/screenshots/05_scout_verified_passport.png) |

## Tech Stack

- **AI & Vision:** Google Gemini Multimodal API (`gemini-3.5-flash-lite` with automatic fallback chain to `gemini-3.1-flash-lite` / `gemini-3.8-flash` & offline template fallback), MediaPipe `PoseLandmarker`, OpenCV, NumPy, SciPy, `ffmpeg`
- **Backend (`apps/api`):** Python 3.12, FastAPI, SQLAlchemy (SQLite locally; PostgreSQL-ready), JWT + `bcrypt` auth, ReportLab PDF export
- **Frontend (`apps/web`):** Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4 (logical RTL properties & WCAG AAA high-contrast theme), Web Speech API TTS

## Running Locally

### 1. Backend (`apps/api`)
```bash
cd apps/api
cp .env.example .env   # Add GEMINI_API_KEY (optional — falls back cleanly if omitted)
uv sync --python 3.12
uv run uvicorn app.main:app --reload --port 8000
```

### 2. Frontend (`apps/web`)
```bash
cd apps/web
npm install
npm run dev
```
Open `http://localhost:3000`. All seeded demo roles authenticate via JWT using password `demo1234` (e.g., `coach@kinetiq.demo`, `scout@kinetiq.demo`, `tariq.t54@kinetiq.demo`).

### 3. Tests & Quality Checks
```bash
cd apps/api && uv run ruff check . && uv run pytest -v
cd apps/web && npx tsc --noEmit && npm run lint && npm run build
```

## Team KinetiQ Para

- **Malawige Inusha Thathsara Gunasekara**
- **K. T. H. Amanda Ariyawansa**
- **Abeywickramalage Madhura Ravishan Abeywickrama**
- **Thimbiripalage Raneesha Sewwandhi Fernando**
