# 🥗 EcoFeast — Real-Time Food Waste Redistribution Platform

EcoFeast connects restaurants, bakeries, and grocers with surplus food to nearby NGOs and
shelters, using a machine learning model to predict how fresh a donation is and how long it's
safe to distribute — so NGOs can prioritize pickups before food goes to waste.

Built with **Django + Django REST Framework** on the backend, a **Leaflet.js + OpenStreetMap**
live map on the frontend, and a **scikit-learn RandomForest model** for freshness prediction.

## Why

An estimated 40% of food produced globally is wasted, while food insecurity remains a major
problem in the same cities where that waste happens. EcoFeast is a small step toward closing
that gap — helping donors list surplus food in seconds and helping NGOs know exactly what to
pick up first.

## Features

- 📍 **Live pickup dashboard** — Leaflet.js map showing every active donation, pinned to the
  donor's location, with a side panel listing details and one-click claiming.
- 🧠 **ML freshness scoring** — a RandomForest model predicts a 0–100 freshness score and
  estimated safe-hours-remaining for every donation, based on food type, time since
  preparation, and storage temperature.
- 🔗 **REST API** — full CRUD for donors, NGOs, and donations, plus custom actions to `claim`
  a donation and mark it `picked_up`.
- 🔁 **Auto re-scoring** — freshness can be recalculated on demand (e.g. from a scheduled job)
  so scores stay accurate as time passes.

## Tech Stack

| Layer | Tech |
|---|---|
| Backend | Django 6, Django REST Framework |
| ML | scikit-learn (RandomForestRegressor), pandas, numpy |
| Frontend | Leaflet.js, OpenStreetMap tiles, vanilla JS |
| Database | SQLite (dev) — swap `DATABASES` in `settings.py` for Postgres in production |

## Project Structure

```
ecofeast/
├── ecofeast/              # Django project config (settings, root urls)
├── donations/
│   ├── models.py          # Donor, NGO, FoodDonation
│   ├── views.py           # REST viewsets + claim/rescore actions
│   ├── serializers.py
│   ├── urls.py
│   ├── admin.py
│   ├── ml/
│   │   ├── train_freshness_model.py   # trains & saves the RandomForest model
│   │   ├── predict.py                 # inference wrapper used by views.py
│   │   └── freshness_model.pkl        # trained model artifact
│   ├── management/commands/seed_demo.py   # seeds sample Vadodara-area data
│   └── templates/donations/dashboard.html # Leaflet map + pickup UI
├── requirements.txt
└── manage.py
```

## How the freshness model works

`donations/ml/train_freshness_model.py` builds a synthetic training set based on standard
food-safety heuristics — perishables (cooked meals, dairy) spoil faster and are more
temperature-sensitive than shelf-stable goods (packaged/dry). It trains two
`RandomForestRegressor` models:

- one predicting a **0–100 freshness score**
- one predicting **estimated safe hours remaining**

from three inputs: `food_type`, `hours_since_prep`, and `storage_temp_c`.

> In production this would be retrained on real spoilage/cold-chain data collected from
> donor feedback, but the heuristic-based synthetic set already produces a working,
> explainable model (MAE ≈ 2.7 points on the freshness score, ≈ 1.3 hours on time remaining).

Retrain any time with:
```bash
python donations/ml/train_freshness_model.py
```

## Getting Started

```bash
# 1. Clone and enter the project
git clone https://github.com/<your-username>/ecofeast.git
cd ecofeast

# 2. Create a virtual environment and install dependencies
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Set up the database
python manage.py migrate

# 4. (Optional) train the freshness model — a trained model is already included
python donations/ml/train_freshness_model.py

# 5. Seed sample data (Vadodara-area donors, NGOs, and donations)
python manage.py seed_demo

# 6. Run the server
python manage.py runserver
```

Then open:
- **Dashboard:** http://127.0.0.1:8000/ — live map + donation list
- **API root:** http://127.0.0.1:8000/api/donations/
- **Admin panel:** http://127.0.0.1:8000/admin/ *(run `python manage.py createsuperuser` first)*

## API Overview

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/donations/` | List all donations with live freshness scores |
| POST | `/api/donations/` | Create a new donation (auto-scored on save) |
| POST | `/api/donations/{id}/claim/` | An NGO claims a donation (`{"ngo_id": 1}`) |
| POST | `/api/donations/{id}/mark_picked_up/` | Mark a claimed donation as picked up |
| POST | `/api/donations/{id}/rescore/` | Recompute freshness score on demand |
| GET/POST | `/api/donors/`, `/api/ngos/` | Manage donor and NGO records |

## Roadmap

- [ ] SMS/WhatsApp notifications to nearby NGOs when a high-priority donation is posted
- [ ] Route optimization for multi-stop NGO pickups
- [ ] Donor-side mobile app for one-tap listing with a photo
- [ ] Real spoilage dataset to replace the synthetic training data

## License

MIT
