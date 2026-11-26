# Crane Design Studio

A small Flask + SQLite full-stack application for creating, previewing, saving, reopening and editing conceptual single-girder overhead crane layouts. The SVG contains a front elevation and a top/plan view with input-driven span and lifting-height dimensions.

> **Engineering limitation:** this is a parametric concept visualizer, not a crane sizing tool, certified engineering calculation, or fabrication drawing. Structural member sizes, wheel loads, deflection, stability, hoist selection, duty classification and building reactions are not calculated. Illustrative component proportions are explicitly estimates.

## Requirements

- Python 3.10+
- pip

## Run locally

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Windows CMD: .venv\Scripts\activate.bat
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000. The SQLite database is created automatically at `instance/cranes.db`.

## Run tests

```bash
pytest -q
```

Tests use a temporary SQLite database and do not modify the development database.

## Stack and rationale

- **Flask:** small, understandable Python API and server-rendered entry page.
- **SQLite + Flask-SQLAlchemy:** persistent local relational storage with minimal setup.
- **Vanilla JavaScript:** keeps the frontend lightweight; no build step.
- **SVG:** resolution-independent drawing output that can be inspected in the browser.
- **Pytest:** repeatable tests for validation, API behavior, persistence and SVG output.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/designs` | List saved designs |
| POST | `/api/designs` | Create a design |
| GET | `/api/designs/<id>` | Reopen a design |
| PUT | `/api/designs/<id>` | Replace/update a design's inputs |
| DELETE | `/api/designs/<id>` | Delete a design |
| POST | `/api/preview` | Validate inputs and return SVG |
| GET | `/api/designs/<id>/drawing` | Return saved design's SVG |

Create/update/preview expect `Content-Type: application/json`. Validation failures return HTTP 422 with field-level messages. Malformed JSON returns 400; a wrong content type returns 415; missing records return 404.

Example request:

```json
{
  "name": "Workshop Crane A",
  "capacity_t": 10,
  "span_m": 25,
  "lifting_height_m": 7.9,
  "end_approach_m": 0.235
}
```

## Input rules and assumptions

| Input | Accepted range | Basis |
|---|---:|---|
| Capacity | 1–20 tonnes | Starter product scope assumption; not a manufacturer limit |
| Span | 5–30 m | Starter product scope assumption; not a manufacturer limit |
| Lifting height | 3–20 m | Starter product scope assumption; not a manufacturer limit |
| End approach | 0.1–1.5 m | Editable conceptual input range; not a verified clearance standard |
| Lifting height vs span | Height may not exceed 2 × span | Simple plausibility guard for this demo only, not an engineering rule |


## Drawing geometry and provenance

- Span and lifting height are taken directly from user inputs and displayed in millimetres (`m × 1000`).
- The front and plan views are schematic representations based on the views in the assignment's reference drawing.
- Girder depth, trolley size and end-carriage proportions are illustrative visual estimates used only to make a readable schematic. They are not derived from FEM, EN, CMAA, manufacturer catalogues or structural calculations.
- End approach is shown as a user-entered annotation; this simplified drawing does not claim to model a verified hook clearance envelope.
- No wheel loads, crane self-weight, structural adequacy or building interface values are inferred.

Before engineering use, replace illustrative proportions with engineer-approved geometry and verified source data, and add checks for the applicable standards and manufacturer design rules.

## Known limitations

- Single-girder conceptual layout only.
- Front elevation and plan view only; no detailed section A-A, title block, bill of materials or CAD export.
- No authentication, multi-user access, audit trail or concurrent editing controls.
- No structural calculations, load combinations, fatigue/duty verification, wheel-load calculations or compliance certification.
- SQLite is intended for local demonstration, not high-concurrency deployment.

## Time spent

3 Hours

