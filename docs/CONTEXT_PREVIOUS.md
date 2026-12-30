# UOSM Component Lab — project context update
**Date:** 2026-11-25 | **Status:** proposal, not approved implementation scope

## Purpose
Transfer the current club context into the existing Component Lab / Data Lab conversation. Preserve existing work and distinguish verified implementation from proposals. The goal is engineering utility and a possible future track-aware race analytics system, not a rewrite of the telemetry application.

## Verified repository baseline
- Frontend: https://github.com/UOSupermileage/Telemetry_Frontend (main).
- Backend: https://github.com/UOSupermileage/Telemetry_Backend (main).
- Component Lab: https://github.com/UOSupermileage/Telemetry_Frontend/pull/26, open and unmerged at review; fork `Josuebanza/Telemetry_Frontend`, branch `feat/component-lab-exploratory-insights`, head `0c2919dd5cbf51d61dfe03dff44354ede9116f4e`. Recheck before acting.
- PR #26 describes configurable XY scatter charts, historical/API datasets, Pearson/Spearman correlations, linear and binned-median trends, exploratory operating regions, unusual-point indicators, contextual help and documentation. Author reports build and 19 tests passing; not independently rerun.
- Key changed files: `docs/component-lab.md`, `src/components/ScatterChart.jsx`, `src/pages/ComponentLabPage.jsx`, `src/services/componentLabApi.js`, `src/services/scatterInsights.js`, `src/services/scatterStatistics.js`, associated tests and historical JSON dataset. Existing production Analysis and backend are not changed by PR #26.
- Main frontend: React/Vite, uPlot, runs/management/analysis, API-backed CSV import/export, point-budgeted charts, zoom/cursor synchronization, documented Nginx/Docker configuration. README explicitly states no WebSocket or SSE. Main backend: FastAPI, PostgreSQL, telemetry import/data/export, analytics summaries, Docker deployment documented. No documented distance/power/energy response fields in current unit audit.
- Sources: https://github.com/UOSupermileage/Telemetry_Frontend/blob/main/README.md ; https://github.com/UOSupermileage/Telemetry_Backend/blob/main/README.md ; https://github.com/UOSupermileage/Telemetry_Backend/blob/main/docs/telemetry-units.md .

## Other club work
Simon showed a Grafana/InfluxDB prototype on Nov 20: GPS map, accelerometer gauges, speed and smoothed speed. Networking presentation Nov 20 places Grafana/InfluxDB on SUPER-HOST01 and frontend/backend test VMs on SUPER-HOST02. Telegraf ingestion is plausible from the noisy Nov 23 transcript, but not verified. Do not assume InfluxDB replaces PostgreSQL or that Grafana is the source of truth.
Telemetry V2 presentation Nov 3 describes C/Linux acquisition, processed CSV at 10 Hz, MQTT publication at 1 Hz, QoS 1 and buffered reconnect. Actual GPS fix frequency is unconfirmed; sample loop frequency is not GPS frequency. The in-car display documentation describes read-only CAN reception and partial NEW_LAP/efficiency features; driver assistance is future, not authorization to send CAN messages.

## New project direction (proposal)
First: GPS lap detection and manually versioned sector boundaries. Use a directed finite virtual gate, projected coordinates, crossing interpolation, ordered gate state machine, rearming, fix validity, gap handling, wrong-way rejection and incomplete-lap flags. Validate with labeled replay and agree timing tolerance after data inspection. Next: sector duration, entry/exit speed, acceleration/deceleration, distance, energy and efficiency with coverage. Align laps by distance/track position before comparing. Historical reference first; no ML required for MVP.
Future: live analytics, reference-lap deltas, burn/coast analysis, physical models, constrained optimization, energy/time prediction, advisory driver feedback with safety and competition review. No direct vehicle actuation.
Bootcamp: https://schmid-elektronik.ch/bootcamp-sem26/ ; Data & Telemetry Bootcamp 2026 slides 10–16, 43–48 (line segment intersection, lap splitting, Haversine, distance-aligned comparisons). Noisy Nov 23 transcript supports discussion of start lines, sectors, GPS precision, entry/exit speed, acceleration and reference comparison, but exact speaker attribution and decisions are uncertain.

## Architecture options
A (recommended pilot): Grafana for quick monitoring/diagnostics; custom React/FastAPI for engineering workflows and shared lap/sector algorithms. Canonical data/metric contract; avoid duplicated ingestion and inconsistent calculations. PostgreSQL for existing runs, evaluate InfluxDB for time series, source-of-truth ownership to be approved.
B: custom UI only, retaining suitable databases/collectors. Same shared computation, but team must implement monitoring/alerts/live charts; evaluate maintenance cost. Neither option requires removing Simon's prototype or replacing existing backend now.

## Contract and correctness guardrails
Legacy stored/API/CSV: tick milliseconds since boot; speed m/h; current mA; voltage mV; throttle tenths of percent. Display conversion exactly once. V2 `ts`, GPS fields and sensor units must be mapped explicitly after confirmation, not assumed compatible. Boot ticks are not epoch time; preserve run/boot identity. Handle nulls, gaps, duplicate/out-of-order messages, sampling bias, and coverage. Power W = V × I after conversion; energy Wh = integral P dt / 3600 (dt seconds). No fabricated GPS or sensor values; no implied causation from correlation. Validate all metrics with Mechanical/Electrical.

## Component Lab next steps
1. Inspect existing code, tests, documentation, current branch and actual local working changes before modifying anything.
2. Preserve existing functionality and read-only experimental status. Distinguish reusable scatter/statistics modules from future GPS/event/analytics logic; avoid building a second production Analysis page.
3. Inventory gaps for lap/sector-aware filtering, source provenance, distance-aligned comparisons and future live inputs. Propose smallest compatible extension; use synthetic fixtures explicitly labeled if real GPS data unavailable.
4. Keep algorithms independent from React and API transport where practical. Do not change backend contracts or add production dependencies without review. Separate pure analysis tests from integration tests.
5. Deliver an audit, prioritized backlog, candidate file changes, acceptance tests and questions for the leads. Do not implement, commit, merge or deploy until user explicitly requests implementation.

## Review roles (suggested, not assigned)
Kaleb: software/backend scope, data and API ownership. Simon: electrical/embedded data sources, GPS accuracy, MQTT/Grafana, CAN boundary. Chloe: frontend architecture, Component Lab integration. Mechanical: usefulness and validity of engineering metrics. Request only isolated MVP authorization and access to labeled GPS data initially.

## Missing evidence
Raw Nov 19/20 GPS recording, actual Grafana/Telegraf config, current deployed service status, agreed V2 schema and GPS fix cadence, labeled crossing ground truth, official target circuit and competition rules. Audio was not independently retranscribed; noisy transcript should not be treated as a specification. Some prior attachment references may expire; reattach originals when exact verification is necessary.
