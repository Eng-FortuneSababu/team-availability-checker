# Team Availability Dashboard

A small Flask and SQLite dashboard that shows team members as cards with availability toggles. Each toggle is saved to the database. A card turns green when the member is available and grey when they are not, and its colour changes only after the server confirms the save. If a save fails, the toggle switches back and an error appears.

## Features

- SQLite `members` table (`id`, `name`, `role`, `available`) seeded with 7 sample members on first run
- `GET /members` and `PATCH /members/<id>` JSON API
- Card per member with a toggle switch
- Header count of available members, updated after each confirmed change
- Optimistic toggle with server confirmation, revert and error message on failure
- Responsive layout: one column on phones, several columns on wider screens

## Screenshots

| Desktop | Phone |
|---|---|
| ![Desktop dashboard](docs/screenshot-desktop.png) | ![Phone dashboard](docs/screenshot-phone.png) |

## Setup

Requires Python 3.9 or newer.

```bash
git clone https://github.com/<your-username>/team-availability.git
cd team-availability
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Open http://127.0.0.1:5000. The database file `team.db` is created automatically on first run. Delete it to reset the sample data.

## Run the tests

```bash
python -m pytest -q
```

## API

| Method | Path | Body | Response |
|---|---|---|---|
| GET | `/members` | none | `200` list of `{id, name, role, available}` |
| PATCH | `/members/<id>` | `{"available": true}` or `false` | `200` updated member; `400` invalid body; `404` unknown id |

Example:

```bash
curl -X PATCH http://127.0.0.1:5000/members/2 \
  -H "Content-Type: application/json" \
  -d '{"available": true}'
```

## Project layout

```
app.py                 Flask app, routes, database setup
templates/index.html   Dashboard page
static/app.js          Card rendering, toggle handling, API calls
static/style.css       Layout, colours, toggle switch, responsive rules
tests/test_api.py      API tests
docs/                  Screenshots for this README
```

## Publishing to GitHub

```bash
git init
git add .
git commit -m "Team availability dashboard"
gh repo create team-availability --public --source=. --push
```
