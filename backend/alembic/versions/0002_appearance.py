"""Split the theme into a style (jukebox | classic) and an appearance (light | dark | auto).

Revision ID: 0002_appearance
Revises: 0001_initial
Create Date: 2026-12-20
"""

from alembic import op

revision = "0002_appearance"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

STATEMENTS = [
    "ALTER TABLE users ADD COLUMN appearance text NOT NULL DEFAULT 'light'"
    " CONSTRAINT users_appearance_check CHECK (appearance IN ('light', 'dark', 'auto'))",
    # The old 'dark'/'light' themes were the classic look in that mode.
    "UPDATE users SET appearance = theme WHERE theme IN ('dark', 'light')",
    "ALTER TABLE users DROP CONSTRAINT users_theme_check",
    "UPDATE users SET theme = 'classic' WHERE theme IN ('dark', 'light')",
    "ALTER TABLE users ADD CONSTRAINT users_theme_check CHECK (theme IN ('jukebox', 'classic'))",
]

DOWNGRADE = [
    "ALTER TABLE users DROP CONSTRAINT users_theme_check",
    "UPDATE users SET theme = CASE WHEN appearance = 'dark' THEN 'dark' ELSE 'light' END WHERE theme = 'classic'",
    "ALTER TABLE users ADD CONSTRAINT users_theme_check CHECK (theme IN ('jukebox', 'dark', 'light'))",
    "ALTER TABLE users DROP COLUMN appearance",
]


def upgrade() -> None:
    for statement in STATEMENTS:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
