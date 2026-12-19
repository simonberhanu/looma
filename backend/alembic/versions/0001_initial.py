"""Initial schema: users, targets, activities, meals, hydration, sleep.

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-19
"""

from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

# Plain statements (one per entry) so the same list can be applied with any SQL runner.
STATEMENTS = [
    """
    CREATE TABLE users (
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        email text NOT NULL UNIQUE CHECK (email = lower(email)),
        password_hash text NOT NULL,
        display_name text NOT NULL CHECK (char_length(display_name) BETWEEN 1 AND 40),
        timezone text NOT NULL DEFAULT 'UTC',
        theme text NOT NULL DEFAULT 'jukebox' CHECK (theme IN ('jukebox', 'dark', 'light')),
        created_at timestamptz NOT NULL DEFAULT now(),
        updated_at timestamptz NOT NULL DEFAULT now()
    )
    """,
    """
    CREATE TABLE user_targets (
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        effective_from date NOT NULL,
        active_minutes smallint NOT NULL CHECK (active_minutes BETWEEN 5 AND 600),
        calories smallint NOT NULL CHECK (calories BETWEEN 800 AND 8000),
        protein_g smallint NOT NULL CHECK (protein_g BETWEEN 0 AND 600),
        water_glasses smallint NOT NULL CHECK (water_glasses BETWEEN 1 AND 30),
        sleep_minutes smallint NOT NULL CHECK (sleep_minutes BETWEEN 180 AND 840),
        wind_down_at time NOT NULL,
        created_at timestamptz NOT NULL DEFAULT now(),
        UNIQUE (user_id, effective_from)
    )
    """,
    """
    CREATE TABLE activities (
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        log_date date NOT NULL,
        title text NOT NULL CHECK (char_length(title) BETWEEN 1 AND 80),
        kind text NOT NULL CHECK (kind IN ('yoga', 'cardio', 'strength', 'walk', 'other')),
        minutes smallint NOT NULL CHECK (minutes BETWEEN 1 AND 1440),
        note text,
        created_at timestamptz NOT NULL DEFAULT now()
    )
    """,
    "CREATE INDEX ix_activities_user_date ON activities (user_id, log_date)",
    """
    CREATE TABLE meals (
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        log_date date NOT NULL,
        slot text NOT NULL CHECK (slot IN ('breakfast', 'lunch', 'dinner', 'snack')),
        name text NOT NULL CHECK (char_length(name) BETWEEN 1 AND 80),
        calories smallint NOT NULL CHECK (calories BETWEEN 0 AND 5000),
        protein_g smallint NOT NULL CHECK (protein_g BETWEEN 0 AND 500),
        status text NOT NULL DEFAULT 'eaten' CHECK (status IN ('planned', 'eaten')),
        created_at timestamptz NOT NULL DEFAULT now()
    )
    """,
    "CREATE INDEX ix_meals_user_date ON meals (user_id, log_date)",
    """
    CREATE TABLE hydration (
        user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        log_date date NOT NULL,
        glasses smallint NOT NULL CHECK (glasses BETWEEN 0 AND 40),
        updated_at timestamptz NOT NULL DEFAULT now(),
        PRIMARY KEY (user_id, log_date)
    )
    """,
    """
    CREATE TABLE sleep_sessions (
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        sleep_date date NOT NULL,
        bed_at timestamptz NOT NULL,
        wake_at timestamptz NOT NULL,
        duration_min smallint NOT NULL CHECK (duration_min BETWEEN 1 AND 1440),
        quality_pct smallint NOT NULL CHECK (quality_pct BETWEEN 0 AND 100),
        rested_rating smallint CHECK (rested_rating BETWEEN 1 AND 5),
        created_at timestamptz NOT NULL DEFAULT now(),
        updated_at timestamptz NOT NULL DEFAULT now(),
        CHECK (wake_at > bed_at),
        UNIQUE (user_id, sleep_date)
    )
    """,
]


def upgrade() -> None:
    for statement in STATEMENTS:
        op.execute(statement)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS sleep_sessions, hydration, meals, activities, user_targets, users")
