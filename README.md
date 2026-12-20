# Looma

A calm habit tracker for **fitness, nutrition and sleep**. It's styled in the *Diner jukebox* theme, with a dark mode.

It's built mobile-first. From 840 px wide it switches to a desktop layout: a sidebar, cards in columns, a "Logged today" panel, and centered dialogs instead of bottom sheets.

Appearance can be Light, Dark or Auto (follows the device). Style can be Jukebox or Classic (the original Looma neutrals). Both are saved to your account and set under Profile. The moon/sun button on Today flips light and dark.

- **Frontend:** Vue 3 + TypeScript + Vite, Pinia, Vue Router. Charts are hand-drawn SVG, with no chart library.
- **Backend:** FastAPI, SQLAlchemy 2 (async) + asyncpg, Alembic, Pydantic v2.
- **Database:** Neon Postgres. Project `looma` (`sweet-thunder-76999278`), region `aws-us-west-2`, database `looma`, with branches `main` (production) and `dev`.

```
looma/
├── backend/                 FastAPI app
│   ├── app/
│   │   ├── core/            settings, DB engine (Neon-aware), sessions, dates
│   │   ├── models/          SQLAlchemy models
│   │   ├── schemas/         request/response models
│   │   ├── services/        targets, scoring rules, daily totals, Today/Insights builders
│   │   └── api/routes/      auth + profile, logs (fitness/nutrition/sleep), views
│   ├── alembic/             migrations (applied on every deploy)
│   └── tests/               pytest against a disposable Postgres
└── frontend/                Vue app
    └── src/
        ├── styles/          theme tokens (jukebox | classic, light | dark) and base styles
        ├── api/             typed fetch client
        ├── stores/          auth + Today
        ├── components/      layout, ui, charts, today cards, sheets
        └── views/           Today, Habits, Insights, Profile, sign-in
```

## Run it locally

You need Python 3.12+, [uv](https://docs.astral.sh/uv/) and Node 20+.

### 1. Backend

```bash
cd backend
cp .env.example .env
```

Fill in `.env`:

- `DATABASE_URL`: in the Neon console, open **looma → Connect**, pick the `dev` branch and turn **connection pooling on**.
- `DATABASE_URL_DIRECT`: the same string with pooling off.
- `SESSION_SECRET`: any random string of 32+ characters.

Then run:

```bash
uv sync
uv run alembic upgrade head   # brings your Neon branch up to date
uv run uvicorn app.main:app --reload --port 8000
```

API docs: <http://localhost:8000/api/docs>

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. Vite forwards `/api` to `:8000`, so the session cookie stays same-origin.

### One deploy

```bash
cd frontend && npm run build
cd ../backend && FRONTEND_DIST=../frontend/dist uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

FastAPI then serves both the API and the built app from one origin. Use `COOKIE_SECURE=true` behind HTTPS.

## Deploy on Render

The repo includes a `Dockerfile`, which builds the Vue app and serves it with the API from one service, and a `render.yaml` Blueprint.

1. In Render, tap **+ New → Blueprint**, connect GitHub, and pick `simonberhanu/looma`.
2. When asked, paste two strings from the Neon console (**looma → Connect**, branch **main**):
   - `DATABASE_URL`: the pooled connection string.
   - `DATABASE_URL_DIRECT`: the same with pooling off.

   Render generates `SESSION_SECRET` for you.
3. Apply. The first build takes a few minutes. The app is then live at `https://looma-….onrender.com`.

On start, the container runs `alembic upgrade head` (a no-op while the schema is current), then uvicorn on `$PORT`.

`/api/health` doesn't touch the database, so Neon can still scale to zero. `/api/health/db` checks the connection.

On the free plan, the service sleeps after 15 idle minutes, so the first visit after that takes about a minute.

## Tests

```bash
cd backend && uv run pytest          # needs a throwaway Postgres; set TEST_DATABASE_URL
cd frontend && npm test && npm run typecheck
```

The default for `TEST_DATABASE_URL` is `postgresql://postgres@localhost:5433/looma_test`. **The tests drop and recreate its `public` schema**, so never point them at Neon.

## How it works

- **One request per screen.** `GET /api/v1/today?date=` returns everything the Today screen draws. `GET /api/v1/insights/week?start=` powers both Habits and Insights.
- **Local calendar dates.** Logs carry the user's local `log_date`. Sleep is filed under the wake-up date, so this morning's card shows last night.
- **Targets are effective-dated.** Saving targets writes a row starting today, and past days keep the goals they had.
- **Check-ins and streaks.** A day counts if anything was logged in any pillar. The streak doesn't break until the day is over.
- **Goal rules** (`backend/app/services/scoring.py`):

  | Goal | Met when |
  |---|---|
  | Active minutes | at or above the target |
  | Calories | within ±10% of the target |
  | Protein | at or above the target |
  | Water | at or above the target |
  | Sleep | within 15 min of the target |
  | Wind-down | in bed within 15 min of the wind-down time |

- **Sleep quality** is scored out of 100: 60 points for duration vs goal, 20 for bedtime vs wind-down, and 20 for how rested you feel (1–5). The sleep sheet previews it with the same rule (`frontend/src/lib/sleep.ts`).
- **Auth.** Email + password (argon2), with a signed session in an httpOnly, SameSite=Lax cookie.
- **Neon.** The app uses the pooled endpoint with asyncpg's statement cache off. Alembic uses the direct endpoint.

## API

| Method | Path |
|---|---|
| POST | `/api/v1/auth/register`, `/auth/login`, `/auth/logout` |
| GET | `/api/v1/auth/me` |
| PATCH | `/api/v1/me` (name, time zone, theme) |
| GET | `/api/v1/today?date=` |
| GET | `/api/v1/insights/week?start=` |
| GET, PUT | `/api/v1/targets` |
| GET, POST, PATCH, DELETE | `/api/v1/activities` |
| GET, POST, PATCH, DELETE | `/api/v1/meals` (`status`: planned or eaten) |
| PUT | `/api/v1/hydration/{date}` (absolute glass count) |
| GET, PUT, DELETE | `/api/v1/sleep/{date}` |

## Not in the MVP yet

- Custom habits
- Reminders (e.g. a wind-down notification)
- Wearable or Health imports
- A food database
- Offline sync
- Password reset
- Rate limiting on sign-in
