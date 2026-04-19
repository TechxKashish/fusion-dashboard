# 🛰 FUSION INTEL — Multi-Source Intelligence Fusion Dashboard

A tactical dark-themed intelligence dashboard visualizing OSINT, HUMINT, and IMINT data on an interactive geospatial map.

🌐 Live Demo

🚀 Explore the app:
https://fusion-dashboard-4f7yhcurnfaesczd3kgkr3.streamlit.app/

## Features

- **Geospatial Map** — Interactive Plotly/Mapbox terrain map with hover-over intel popups
- **Intel Board** — Priority-sorted intelligence cards with keyword search
- **IMINT Viewer** — Grid viewer for satellite/UAV imagery linked to map coordinates
- **Analytics** — Type distribution, priority breakdown, confidence heatmap, timeline
- **Raw Data** — Filterable table with CSV export
- **Drag & Drop Upload** — CSV/JSON reports + JPEG imagery ingestion
- **Live Filters** — Filter by type, priority, status from sidebar

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data Format (data.csv)

Required columns:
| Column | Description |
|---|---|
| `id` | Unique identifier (e.g., OSN-001) |
| `type` | `OSINT`, `HUMINT`, or `IMINT` |
| `latitude` | Decimal latitude |
| `longitude` | Decimal longitude |
| `priority` | `CRITICAL`, `HIGH`, `MEDIUM`, or `LOW` |
| `status` | `ACTIVE`, `PENDING`, `VERIFIED`, `CONFIRMED`, `ARCHIVED` |
| `source` | Data source name |
| `details` | Intelligence description |
| `image` | Filename in `images/` folder (e.g., img1.jpg) |
| `timestamp` | Date (YYYY-MM-DD) |
| `confidence` | Integer 0–100 |

## Adding Images

Place `.jpg` / `.jpeg` files in the `images/` folder.
The filename must match the `image` column in your CSV.
You can also upload images directly via the sidebar.

## File Structure

```
fusion_dashboard/
├── app.py              ← Main application
├── data.csv            ← Intelligence data
├── requirements.txt    ← Dependencies
└── images/
    ├── img1.jpg
    ├── img2.jpg
    └── ...
```
