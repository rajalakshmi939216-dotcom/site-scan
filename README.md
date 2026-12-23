[README.md](https://github.com/user-attachments/files/36742186/README.md)
# SiteScan: AI-Powered Post-Disaster Building Damage Assessment & Emergency Response Prioritization System

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Leaflet](https://img.shields.io/badge/Maps-Leaflet.js-199900?logo=leaflet&logoColor=white)
![Chart.js](https://img.shields.io/badge/Charts-Chart.js-FF6384?logo=chartdotjs&logoColor=white)

> **Important Safety & Honesty Disclaimer**
> - **Demonstration Mode:** When no trained machine learning model file is placed in `models/`, SiteScan runs in **clearly labelled Demonstration Mode** using deterministic visual heuristics (Pillow + NumPy). It does **not** fabricate fake AI prediction confidence percentages.
> - **Structural Safety:** Automated visual image classification **cannot** prove a building is structurally safe. Hidden interior, column, or foundation damage may not appear in exterior photos. All **Severe**, **Moderate**, or uncertain cases must be referred to a **licensed structural engineer** for on-site inspection.
> - **Fictional Demo Data:** Pre-loaded dashboard records and map pins represent fictional sample structures inside a simulated district (*"Harborview District"*) for demonstration purposes only.

---

## Project Description

**SiteScan** is a full-stack disaster management web application built with **Python Flask**, **SQLite**, **Chart.js**, **Leaflet.js**, and a modular Python image-classification backend. It enables emergency response teams to upload building photographs following natural disasters (earthquakes, floods, cyclones, landslides, or fires), screen visible damage, automatically prioritize structures for field inspection, view archived SQLite reports, and visualize disaster-affected sites on an interactive map.

## Problem Statement

After major natural disasters, emergency agencies and civil engineers receive thousands of photos and field reports simultaneously. Manual triage is slow, error-prone, and difficult to visualize spatially — delaying inspection of severely compromised structures while engineers spend time manually sorting intact buildings.

## Objectives

1. Provide a unified command dashboard summarizing reported buildings, assessed structures, and damage severity ratios.
2. Enable fast, safe image uploads with instant preview and transparent visible-damage screening.
3. Prioritize structures automatically into **High**, **Medium**, and **Low** inspection tiers with actionable next steps.
4. Archive every assessment persistently in SQLite with filtering, sorting, and detailed report views.
5. Visualize affected buildings geographically with color-coded severity pins using Leaflet.js.
6. Design a clean, modular codebase that supports plugging in a real trained PyTorch, TensorFlow/Keras, or ONNX model seamlessly.

---

## Core Features

| Feature | Description |
| :--- | :--- |
| **Landing Page** | Modern hero section with SiteScan SVG branding, aerial disaster-response background, live SQLite snapshot, workflow overview, and quick CTA navigation. |
| **Admin Dashboard** | KPI cards for Total Reported, Total Assessed, Severe, Moderate, and Low-Priority cases; 4 interactive Chart.js visualizations (Doughnut, Bar, Horizontal Bar, Line); and a live priority-sorted queue. |
| **AI Image Analysis** | Drag-and-drop upload with live preview, 3 quick-pick hackathon demo samples, real pixel-feature heuristic analysis (edge density, texture roughness, dark cavity ratio, color irregularity), and clear Demonstration Mode labelling. |
| **Response Prioritization** | Color-coded **High** (red), **Medium** (amber), and **Low** (green) priority badges with tailored engineering next steps and automatic queue sorting. |
| **Building Reports Archive** | Full SQLite-backed table displaying Building ID, photo thumbnail, location, disaster type, damage category, priority, timestamp, search/filter/sort controls, detail modal, and safe delete. |
| **Interactive Damage Map** | Leaflet.js map displaying clearly labelled fictional sample locations with color-coded severity markers, pulsing High-priority pins, severity filter pills, and clickable popups. |
| **Security & Validation** | File extension allowlists (`png`, `jpg`, `jpeg`, `webp`), 8 MB limit, Pillow image integrity verification, decompression-bomb protection, EXIF stripping/re-encoding, UUID filenames, path-traversal protection, parameterized SQL queries, and XSS-safe frontend rendering. |

---

## Technologies Used

- **Frontend:** HTML5, CSS3 (responsive navy/blue/white design system), Vanilla JavaScript
- **Backend:** Python 3.12, Flask 3.x, Werkzeug
- **Database:** SQLite 3 (auto-initialized on startup with fictional demo records)
- **Image Processing / AI Module:** Pillow (PIL) & NumPy (with pluggable hook for ONNX / PyTorch / Keras models)
- **Data Visualization:** Chart.js 4.x
- **Geospatial Mapping:** Leaflet.js 1.9.x + OpenStreetMap tiles
- **Icons & Typography:** Font Awesome 6, Inter (Google Fonts)

---

## Project Structure

```text
SiteScan/
├── app.py                     # Main Flask app, page routes, REST API & security validation
├── config.py                  # App configuration, upload rules & map defaults
├── requirements.txt           # Python dependencies
├── .gitignore
├── README.md
├── database/
│   ├── __init__.py
│   ├── db.py                  # SQLite schema, CRUD operations & fictional sample seed data
│   └── sitescan.db            # Auto-created on first run (ignored by Git)
├── models/
│   ├── __init__.py
│   ├── classifier.py          # Modular AI damage classifier + honest Demonstration Mode
│   └── README_MODEL.md        # Guide to plug in a trained PyTorch / Keras / ONNX model
├── static/
│   ├── css/
│   │   └── style.css          # Responsive theme, dashboard, cards, modals & map styling
│   ├── js/
│   │   ├── main.js            # Shared helpers, XSS escaping, modal & mobile sidebar
│   │   ├── dashboard.js       # Admin KPIs, Chart.js charts & priority queue
│   │   ├── analyze.js         # Upload drag-and-drop, preview & /api/analyze integration
│   │   ├── reports.js         # Search, filters, priority sorting & report deletion
│   │   └── map.js             # Leaflet.js map pins, popups & sidebar fly-to controls
│   └── images/
│       ├── hero-bg.png        # Landing page blue-hour coastal city background
│       ├── sample-none.png    # Demo sample: No Visible Damage
│       ├── sample-moderate.png# Demo sample: Moderate Visible Damage
│       └── sample-severe.png  # Demo sample: Severe Visible Damage
├── templates/
│   ├── base.html              # Shared dashboard shell with sidebar & safety banner
│   ├── index.html             # Landing page
│   ├── dashboard.html         # Admin Command Dashboard
│   ├── analyze.html           # AI Image Analysis workspace
│   ├── reports.html           # Building Reports archive
│   └── map.html               # Interactive Leaflet Damage Map
└── uploads/
    └── .gitkeep               # Validated user-uploaded images (auto-cleaned on delete)
```

---

## Installation Instructions

### 1. Prerequisites
- Python **3.10 or newer** installed and added to your system `PATH`.
- A modern web browser (Chrome, Edge, Firefox, Safari).

### 2. Clone or Open the Project
```bash
git clone https://github.com/your-username/SiteScan.git
cd SiteScan
```

### 3. Create a Virtual Environment & Install Dependencies

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## How to Run the Project

```bash
python app.py
```

By default, the Flask development server starts at:
- **Landing Page:** `http://127.0.0.1:5000/`
- **Admin Dashboard:** `http://127.0.0.1:5000/dashboard`
- **AI Image Analysis:** `http://127.0.0.1:5000/analyze`
- **Building Reports:** `http://127.0.0.1:5000/reports`
- **Interactive Damage Map:** `http://127.0.0.1:5000/map`

> SQLite (`database/sitescan.db`) is created automatically on first launch and pre-populated with 8 clearly labelled fictional sample buildings so charts, queues, and map pins work right away.

---

## REST API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/status` | Returns active inference mode (Demo vs. Trained Model) and safety disclaimer. |
| `GET` | `/api/stats` | Returns KPI totals, Chart.js distributions, timeline counts, and top priority queue. |
| `GET` | `/api/buildings` | Lists building reports (supports `priority`, `damage_category`, `disaster_type`, `search`, `sort`). |
| `GET` | `/api/buildings/<id>` | Returns full JSON detail for a single report. |
| `POST` | `/api/analyze` | Validates an uploaded image (or demo sample), analyzes damage, saves to SQLite, returns `201`. |
| `DELETE` | `/api/buildings/<id>` | Deletes a report and safely removes its uploaded image if user-uploaded. |

---

## Screenshots

> *(Add live screenshots of your running deployment below before publishing on GitHub!)*

| Landing Page | Admin Dashboard |
| :---: | :---: |
| ![Landing Hero Preview](static/images/hero-bg.png) | *Capture `/dashboard` screenshot and place in `static/images/screenshots/dashboard.png`* |

| Demo Sample: No Visible Damage | Demo Sample: Moderate Visible Damage | Demo Sample: Severe Visible Damage |
| :---: | :---: | :---: |
| ![No Visible Damage](static/images/sample-none.png) | ![Moderate Visible Damage](static/images/sample-moderate.png) | ![Severe Visible Damage](static/images/sample-severe.png) |

---

## Future Enhancements

- **Trained Deep Learning Model:** Plug in an ONNX/PyTorch model trained on **xBD** or **RescueNet** datasets (`models/README_MODEL.md`) to output calibrated confidence scores.
- **Grad-CAM / Visual Crack Heatmaps:** Highlight detected fracture and debris regions directly over uploaded building photographs.
- **Role-Based Authentication:** Add login portals for field volunteers, licensed structural engineers, and municipal administrators.
- **PDF & CSV Report Export:** Generate printable emergency inspection dossiers for offline field dispatch.
- **Offline-First Progressive Web App (PWA):** Support field photo queuing when cellular networks fail after disasters.
- **Satellite / Drone Imagery Batch Analysis:** Process aerial orthomosaics for district-wide rapid damage heatmaps.

---

## License

Developed as an educational / hackathon prototype. Released under the MIT License (add a `LICENSE` file if publishing publicly).
