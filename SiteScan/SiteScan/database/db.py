"""SQLite database helper, schema initialization, and query functions for SiteScan."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

PRIORITY_RANK = {"High": 1, "Medium": 2, "Low": 3}


def get_connection(db_path: str) -> sqlite3.Connection:
    """Create a SQLite connection with row dictionary access."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: str, seed_demo: bool = True) -> None:
    """Initialize SQLite schema and optionally seed fictional demo records."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS buildings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                building_code TEXT NOT NULL UNIQUE,
                building_name TEXT NOT NULL,
                disaster_type TEXT NOT NULL,
                location_label TEXT NOT NULL,
                latitude REAL,
                longitude REAL,
                image_filename TEXT NOT NULL,
                image_source TEXT NOT NULL DEFAULT 'upload',
                damage_category TEXT NOT NULL,
                priority TEXT NOT NULL,
                model_mode TEXT NOT NULL,
                confidence_score REAL,
                visual_metrics_json TEXT NOT NULL DEFAULT '{}',
                explanation TEXT NOT NULL,
                recommended_actions_json TEXT NOT NULL DEFAULT '[]',
                inspector_notes TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Assessed',
                is_sample INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_buildings_priority
            ON buildings (priority, created_at DESC)
            """
        )
        conn.commit()

        if seed_demo:
            count = conn.execute("SELECT COUNT(*) FROM buildings").fetchone()[0]
            if count == 0:
                _seed_sample_records(conn)
                conn.commit()


def _seed_sample_records(conn: sqlite3.Connection) -> None:
    """Seed clearly labelled fictional sample disaster assessment records."""
    now = datetime.now()

    samples = [
        {
            "building_code": "SS-DEMO-101",
            "building_name": "Harborview Civic Annex (Fictional)",
            "disaster_type": "Earthquake",
            "location_label": "Sector 4 — Harborview District (Fictional Sample)",
            "latitude": 13.0682,
            "longitude": 80.2615,
            "image_filename": "sample-severe.png",
            "image_source": "sample",
            "damage_category": "Severe Visible Damage",
            "priority": "High",
            "model_mode": "Demonstration Mode (Heuristic Visual Analysis)",
            "confidence_score": None,
            "visual_metrics": {
                "edge_density": 0.248,
                "texture_variance": 0.412,
                "dark_void_ratio": 0.215,
                "color_irregularity": 0.367,
            },
            "explanation": (
                "High visual edge irregularity, stark dark cavities, and fragmented surface "
                "patterns consistent with major exterior facade distress. This is a "
                "demonstration heuristic result — not a structural safety certification."
            ),
            "recommended_actions": [
                "Immediately restrict public entry and establish a safety perimeter.",
                "Dispatch a licensed structural engineer for urgent on-site evaluation.",
                "Coordinate with local emergency management regarding temporary relocation.",
                "Check adjacent utilities (gas, water, electrical lines) before close inspection.",
            ],
            "inspector_notes": "Pre-loaded fictional hackathon sample record.",
            "status": "Pending Engineering Review",
            "hours_ago": 2,
        },
        {
            "building_code": "SS-DEMO-102",
            "building_name": "Bayfront Medical Wing B (Fictional)",
            "disaster_type": "Earthquake",
            "location_label": "Sector 2 — Bayfront Zone (Fictional Sample)",
            "latitude": 13.0541,
            "longitude": 80.2584,
            "image_filename": "sample-severe.png",
            "image_source": "sample",
            "damage_category": "Severe Visible Damage",
            "priority": "High",
            "model_mode": "Demonstration Mode (Heuristic Visual Analysis)",
            "confidence_score": None,
            "visual_metrics": {
                "edge_density": 0.231,
                "texture_variance": 0.398,
                "dark_void_ratio": 0.194,
                "color_irregularity": 0.341,
            },
            "explanation": (
                "Significant surface discontinuity and high local contrast variance suggest "
                "severe visible deterioration requiring priority field verification."
            ),
            "recommended_actions": [
                "Prioritize immediate structural engineering triage due to critical occupancy.",
                "Evacuate affected wing until cleared by qualified authorities.",
                "Photograph load-bearing columns and stairwells from a safe distance.",
                "Document hazard markers clearly for incoming response teams.",
            ],
            "inspector_notes": "Pre-loaded fictional sample marked critical occupancy.",
            "status": "Pending Engineering Review",
            "hours_ago": 5,
        },
        {
            "building_code": "SS-DEMO-103",
            "building_name": "Northgate Warehouse #7 (Fictional)",
            "disaster_type": "Cyclone",
            "location_label": "Sector 7 — Northgate Industrial Park (Fictional Sample)",
            "latitude": 13.0748,
            "longitude": 80.2392,
            "image_filename": "sample-moderate.png",
            "image_source": "sample",
            "damage_category": "Moderate Visible Damage",
            "priority": "Medium",
            "model_mode": "Demonstration Mode (Heuristic Visual Analysis)",
            "confidence_score": None,
            "visual_metrics": {
                "edge_density": 0.146,
                "texture_variance": 0.264,
                "dark_void_ratio": 0.098,
                "color_irregularity": 0.221,
            },
            "explanation": (
                "Moderate edge density and localized facade texture shifts indicate possible "
                "superficial cracking, broken glazing, or minor cladding damage."
            ),
            "recommended_actions": [
                "Schedule a standard structural inspection within 24–72 hours.",
                "Cordon off walkways beneath loose facade plaster or damaged glass.",
                "Perform interior checks for water intrusion or hairline wall cracks.",
                "Re-assess priority immediately if cracks widen or aftershocks occur.",
            ],
            "inspector_notes": "Pre-loaded fictional cyclone impact sample.",
            "status": "Assessed",
            "hours_ago": 9,
        },
        {
            "building_code": "SS-DEMO-104",
            "building_name": "Riverbend Community Library (Fictional)",
            "disaster_type": "Flood",
            "location_label": "Sector 5 — Riverbend Quarter (Fictional Sample)",
            "latitude": 13.0496,
            "longitude": 80.2368,
            "image_filename": "sample-moderate.png",
            "image_source": "sample",
            "damage_category": "Moderate Visible Damage",
            "priority": "Medium",
            "model_mode": "Demonstration Mode (Heuristic Visual Analysis)",
            "confidence_score": None,
            "visual_metrics": {
                "edge_density": 0.139,
                "texture_variance": 0.251,
                "dark_void_ratio": 0.105,
                "color_irregularity": 0.209,
            },
            "explanation": (
                "Noticeable tonal staining and moderate facade discontinuities warrant "
                "follow-up engineering and moisture safety inspection."
            ),
            "recommended_actions": [
                "Schedule civil and electrical safety inspections before reopening.",
                "Inspect foundation edges for scouring or settlement near floodlines.",
                "Document visible watermarks and spalled plaster for municipal records.",
                "Restrict lower-level access until drainage and wiring are verified safe.",
            ],
            "inspector_notes": "Pre-loaded fictional flood-affected sample.",
            "status": "Assessed",
            "hours_ago": 15,
        },
        {
            "building_code": "SS-DEMO-105",
            "building_name": "Meridian Apartments Block C (Fictional)",
            "disaster_type": "Earthquake",
            "location_label": "Sector 1 — Meridian Avenue (Fictional Sample)",
            "latitude": 13.0631,
            "longitude": 80.2448,
            "image_filename": "sample-moderate.png",
            "image_source": "sample",
            "damage_category": "Moderate Visible Damage",
            "priority": "Medium",
            "model_mode": "Demonstration Mode (Heuristic Visual Analysis)",
            "confidence_score": None,
            "visual_metrics": {
                "edge_density": 0.152,
                "texture_variance": 0.273,
                "dark_void_ratio": 0.089,
                "color_irregularity": 0.232,
            },
            "explanation": (
                "Elevated localized line segments and irregular concrete surface gradients "
                "suggest moderate visible exterior wear requiring timely review."
            ),
            "recommended_actions": [
                "Assign a qualified civil inspector for exterior and stairwell review.",
                "Notify residents to avoid balconies showing cracked plaster.",
                "Record baseline crack measurements for follow-up monitoring.",
                "Escalate to High priority if doors jam or new diagonal cracks appear.",
            ],
            "inspector_notes": "Pre-loaded fictional residential inspection sample.",
            "status": "Assessed",
            "hours_ago": 24,
        },
        {
            "building_code": "SS-DEMO-106",
            "building_name": "Palm Court Residences (Fictional)",
            "disaster_type": "Cyclone",
            "location_label": "Sector 3 — East Promenade (Fictional Sample)",
            "latitude": 13.0589,
            "longitude": 80.2704,
            "image_filename": "sample-none.png",
            "image_source": "sample",
            "damage_category": "No Visible Damage",
            "priority": "Low",
            "model_mode": "Demonstration Mode (Heuristic Visual Analysis)",
            "confidence_score": None,
            "visual_metrics": {
                "edge_density": 0.068,
                "texture_variance": 0.112,
                "dark_void_ratio": 0.041,
                "color_irregularity": 0.098,
            },
            "explanation": (
                "Exterior facade surfaces appear relatively uniform with low irregular edge "
                "density. Absence of visible damage does NOT confirm hidden structural safety."
            ),
            "recommended_actions": [
                "Log as low-priority for routine post-event verification if resources allow.",
                "Advise occupants to report any interior cracks, leaks, or tilting immediately.",
                "Verify roof drainage and loose fixtures after high-wind events.",
                "Do not rely solely on exterior photographs to declare full structural safety.",
            ],
            "inspector_notes": "Pre-loaded fictional intact facade sample.",
            "status": "Assessed",
            "hours_ago": 32,
        },
        {
            "building_code": "SS-DEMO-107",
            "building_name": "Central Station Office Plaza (Fictional)",
            "disaster_type": "Flood",
            "location_label": "Sector 6 — Central Plaza (Fictional Sample)",
            "latitude": 13.0715,
            "longitude": 80.2512,
            "image_filename": "sample-none.png",
            "image_source": "sample",
            "damage_category": "No Visible Damage",
            "priority": "Low",
            "model_mode": "Demonstration Mode (Heuristic Visual Analysis)",
            "confidence_score": None,
            "visual_metrics": {
                "edge_density": 0.074,
                "texture_variance": 0.125,
                "dark_void_ratio": 0.048,
                "color_irregularity": 0.104,
            },
            "explanation": (
                "Consistent structural geometry and low surface disruption observed in the "
                "sample photograph. Routine engineering spot-check still recommended."
            ),
            "recommended_actions": [
                "Keep on the routine monitoring roster behind High and Medium cases.",
                "Perform standard basement moisture and utility check after flooding.",
                "Update report status if new exterior or interior anomalies are reported.",
            ],
            "inspector_notes": "Pre-loaded fictional commercial plaza sample.",
            "status": "Assessed",
            "hours_ago": 46,
        },
        {
            "building_code": "SS-DEMO-108",
            "building_name": "Oakridge Primary School (Fictional)",
            "disaster_type": "Earthquake",
            "location_label": "Sector 8 — Oakridge Heights (Fictional Sample)",
            "latitude": 13.0462,
            "longitude": 80.2478,
            "image_filename": "sample-none.png",
            "image_source": "sample",
            "damage_category": "No Visible Damage",
            "priority": "Low",
            "model_mode": "Demonstration Mode (Heuristic Visual Analysis)",
            "confidence_score": None,
            "visual_metrics": {
                "edge_density": 0.062,
                "texture_variance": 0.108,
                "dark_void_ratio": 0.036,
                "color_irregularity": 0.092,
            },
            "explanation": (
                "No obvious exterior fracturing detected in the visual scan. Because this "
                "is a school facility, a brief official walkthrough is advised before reopening."
            ),
            "recommended_actions": [
                "Queue for routine official clearance inspection before student return.",
                "Inspect non-structural elements such as ceilings, light fixtures, and shelves.",
                "Record visual confirmation in the municipal disaster registry.",
            ],
            "inspector_notes": "Pre-loaded fictional school building sample.",
            "status": "Assessed",
            "hours_ago": 58,
        },
    ]

    # Add 2 clearly labelled "Reported - Awaiting Photo" items or keep all assessed?
    # Keeping a clean distinction via `status` while ensuring dashboard counts work accurately!
    for item in samples:
        created_at = (now - timedelta(hours=item["hours_ago"])).strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            """
            INSERT INTO buildings (
                building_code, building_name, disaster_type, location_label,
                latitude, longitude, image_filename, image_source,
                damage_category, priority, model_mode, confidence_score,
                visual_metrics_json, explanation, recommended_actions_json,
                inspector_notes, status, is_sample, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (
                item["building_code"],
                item["building_name"],
                item["disaster_type"],
                item["location_label"],
                item["latitude"],
                item["longitude"],
                item["image_filename"],
                item["image_source"],
                item["damage_category"],
                item["priority"],
                item["model_mode"],
                item["confidence_score"],
                json.dumps(item["visual_metrics"]),
                item["explanation"],
                json.dumps(item["recommended_actions"]),
                item["inspector_notes"],
                item["status"],
                created_at,
            ),
        )


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a SQLite row into a JSON-ready dictionary."""
    data = dict(row)
    try:
        data["visual_metrics"] = json.loads(data.pop("visual_metrics_json", "{}") or "{}")
    except json.JSONDecodeError:
        data["visual_metrics"] = {}
    try:
        data["recommended_actions"] = json.loads(
            data.pop("recommended_actions_json", "[]") or "[]"
        )
    except json.JSONDecodeError:
        data["recommended_actions"] = []

    if data.get("image_source") == "sample":
        data["image_url"] = f"/static/images/{data['image_filename']}"
    else:
        data["image_url"] = f"/uploads/{data['image_filename']}"
    data["is_sample"] = bool(data.get("is_sample", 0))
    return data


def generate_building_code(db_path: str) -> str:
    """Generate a sequential human-readable Building ID like SS-2026-009."""
    year = datetime.now().year
    with get_connection(db_path) as conn:
        max_id = conn.execute("SELECT COALESCE(MAX(id), 0) FROM buildings").fetchone()[0]
    return f"SS-{year}-{max_id + 1:03d}"


def insert_building_report(db_path: str, record: dict[str, Any]) -> dict[str, Any]:
    """Insert a new assessed building report and return the saved record."""
    created_at = record.get("created_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO buildings (
                building_code, building_name, disaster_type, location_label,
                latitude, longitude, image_filename, image_source,
                damage_category, priority, model_mode, confidence_score,
                visual_metrics_json, explanation, recommended_actions_json,
                inspector_notes, status, is_sample, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["building_code"],
                record["building_name"],
                record["disaster_type"],
                record["location_label"],
                record.get("latitude"),
                record.get("longitude"),
                record["image_filename"],
                record.get("image_source", "upload"),
                record["damage_category"],
                record["priority"],
                record["model_mode"],
                record.get("confidence_score"),
                json.dumps(record.get("visual_metrics", {})),
                record["explanation"],
                json.dumps(record.get("recommended_actions", [])),
                record.get("inspector_notes", ""),
                record.get("status", "Assessed"),
                1 if record.get("is_sample") else 0,
                created_at,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM buildings WHERE id = ?", (cur.lastrowid,)).fetchone()
    return _row_to_dict(row)


def list_building_reports(
    db_path: str,
    priority: str | None = None,
    damage_category: str | None = None,
    disaster_type: str | None = None,
    search: str | None = None,
    sort_by: str = "priority",
) -> list[dict[str, Any]]:
    """List building reports with optional filters and sorting."""
    clauses: list[str] = []
    params: list[Any] = []

    if priority and priority in {"High", "Medium", "Low"}:
        clauses.append("priority = ?")
        params.append(priority)

    if damage_category:
        clauses.append("damage_category = ?")
        params.append(damage_category)

    if disaster_type:
        clauses.append("disaster_type = ?")
        params.append(disaster_type)

    if search:
        like = f"%{search.strip()}%"
        clauses.append(
            "(building_code LIKE ? OR building_name LIKE ? OR location_label LIKE ? OR disaster_type LIKE ?)"
        )
        params.extend([like, like, like, like])

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

    if sort_by == "newest":
        order_sql = "ORDER BY created_at DESC, id DESC"
    elif sort_by == "oldest":
        order_sql = "ORDER BY created_at ASC, id ASC"
    elif sort_by == "code":
        order_sql = "ORDER BY building_code ASC"
    else:
        # Default: Emergency response priority order (High -> Medium -> Low), then newest
        order_sql = (
            "ORDER BY CASE priority "
            "WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END ASC, "
            "created_at DESC, id DESC"
        )

    sql = f"SELECT * FROM buildings {where_sql} {order_sql}"
    with get_connection(db_path) as conn:
        rows = conn.execute(sql, params).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_building_by_id(db_path: str, report_id: int) -> dict[str, Any] | None:
    """Fetch a single building report by numeric ID."""
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM buildings WHERE id = ?", (report_id,)).fetchone()
    return _row_to_dict(row) if row else None


def delete_building_by_id(db_path: str, report_id: int) -> dict[str, Any] | None:
    """Delete a building report by ID and return the deleted record."""
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM buildings WHERE id = ?", (report_id,)).fetchone()
        if not row:
            return None
        deleted = _row_to_dict(row)
        conn.execute("DELETE FROM buildings WHERE id = ?", (report_id,))
        conn.commit()
    return deleted


def get_dashboard_stats(db_path: str) -> dict[str, Any]:
    """Compute summary statistics and chart series for the Admin Dashboard."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM buildings ORDER BY created_at DESC, id DESC"
        ).fetchall()

    records = [_row_to_dict(r) for r in rows]
    total_reported = len(records)
    total_assessed = sum(1 for r in records if r["damage_category"])
    severe_count = sum(1 for r in records if r["damage_category"] == "Severe Visible Damage")
    moderate_count = sum(1 for r in records if r["damage_category"] == "Moderate Visible Damage")
    no_damage_count = sum(1 for r in records if r["damage_category"] == "No Visible Damage")

    priority_counts = {
        "High": sum(1 for r in records if r["priority"] == "High"),
        "Medium": sum(1 for r in records if r["priority"] == "Medium"),
        "Low": sum(1 for r in records if r["priority"] == "Low"),
    }

    disaster_counts: dict[str, int] = {}
    for r in records:
        dt = r["disaster_type"]
        disaster_counts[dt] = disaster_counts.get(dt, 0) + 1

    # Group assessments by calendar date (last 7 active dates)
    daily_counts: dict[str, int] = {}
    for r in records:
        day = r["created_at"][:10]
        daily_counts[day] = daily_counts.get(day, 0) + 1
    sorted_days = sorted(daily_counts.keys())[-7:]
    timeline = {
        "labels": sorted_days,
        "counts": [daily_counts[d] for d in sorted_days],
    }

    priority_queue = sorted(
        records,
        key=lambda x: (PRIORITY_RANK.get(x["priority"], 99), x["created_at"]),
    )[:6]

    return {
        "total_reported": total_reported,
        "total_assessed": total_assessed,
        "severe_cases": severe_count,
        "moderate_cases": moderate_count,
        "low_priority_cases": priority_counts["Low"],
        "no_visible_damage": no_damage_count,
        "sample_records_count": sum(1 for r in records if r["is_sample"]),
        "damage_distribution": {
            "No Visible Damage": no_damage_count,
            "Moderate Visible Damage": moderate_count,
            "Severe Visible Damage": severe_count,
        },
        "priority_distribution": priority_counts,
        "disaster_distribution": disaster_counts,
        "timeline": timeline,
        "priority_queue": priority_queue,
    }
