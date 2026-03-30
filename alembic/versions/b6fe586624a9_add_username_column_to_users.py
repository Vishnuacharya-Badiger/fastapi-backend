"""add username column to users

Revision ID: b6fe586624a9
Revises: 08b34601f5bd
Create Date: 2026-03-27 20:38:47.745799

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b6fe586624a9'
down_revision: Union[str, Sequence[str], None] = '08b34601f5bd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # --- PHASE 1: The Relaxed Addition ---
    # Add the column, but let it be empty (nullable=True) so Postgres doesn't crash
    op.add_column('users', sa.Column('username', sa.String(), nullable=True))

    # --- PHASE 2: The Backfill ---
    # Give every existing user a default username using their ID (e.g., "runner_8")
    op.execute("UPDATE users SET username = 'runner_' || id WHERE username IS NULL")

    # --- PHASE 3: The Lockdown ---
    # Now that it's completely full of data, make it required and unique!
    op.alter_column('users', 'username', nullable=False)
    op.create_unique_constraint('uq_users_username', 'users', ['username'])


def downgrade() -> None:
    op.drop_constraint('uq_users_username', 'users', type_='unique')
    op.drop_column('users', 'username')
