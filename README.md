# Plant Disease Detection App

The project is a Flask application backed by SQLite. Its existing database and
uploaded images are retained when the application is updated.

## Project structure

```text
app.py                    Flask routes and service orchestration
settings.py               Application paths, limits, and API endpoints
database.py               SQLite schema, connections, and account seeding
disease_library.py        Built-in crop and disease reference data
templates/
  index.html              Login and authenticated application pages
  admin.html              Admin dashboard
static/
  css/app.css             Shared responsive application styles
  js/app.js               Browser interactions and API calls
uploads/                  User-uploaded and captured plant images
plant_lab.sqlite3         Persistent SQLite database
requirements.txt          Python dependencies
.env.example              Environment configuration template
```

## Setup

1. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`. Replace every `replace-with-...` value with
   unique values before starting the application. Do not commit `.env`.
   `SECRET_KEY` should be a long random value; `GEMINI_API_KEY` is required for
   AI disease analysis and chat.

4. Start the server:

   ```powershell
   py app.py
   ```

5. Open `http://127.0.0.1:5000`.

The sample environment configuration can create a regular user and an admin
account on a fresh database. On an existing database, matching usernames and
their password hashes are preserved; changing `.env` does not silently reset
accounts. To deliberately rotate the configured account passwords, set
`RESET_ACCOUNT_PASSWORDS=1` for one startup and then return it to `0`.
Configure `SESSION_COOKIE_SECURE=1` when serving over HTTPS.

## Services and behavior

- **Detection and chat:** Google Gemini multimodal generation is called from
  the backend. No AI key is sent to browser code. If the key is absent or the
  provider fails, the application reports an error instead of returning a
  fabricated diagnosis or response.
- **Climate:** Location search and forecasts use Open-Meteo's geocoding and
  forecast APIs. Weather searches are stored in SQLite.
- **Persistence:** User records, analyses, chat messages, reviews, feedback,
  contacts, and weather searches are stored in `plant_lab.sqlite3`.
- **Image capture:** Gallery upload works on mobile and desktop. Camera capture
  requires browser camera permission and a secure context (HTTPS, or localhost).
- **Voice:** Speech recognition and speech output are browser features and
  depend on the browser's available English/Tamil voices.
- **Admin:** Users with an admin role can visit `/admin`; admin API routes
  independently enforce authorization. Password hashes are excluded from
  dashboard records.

## Basic checks

Run the local automated checks with:

```powershell
py -m unittest discover -s tests -v
```

Use the configured user and admin accounts to test their respective login
flows. Then check image upload and analysis with a valid Gemini key, chat,
library search, climate search, history, reviews, feedback, and contact forms.
No live provider call is needed for the automated authentication tests.
