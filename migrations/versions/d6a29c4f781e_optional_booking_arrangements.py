"""Allow bookings without an address.

Revision ID: d6a29c4f781e
Revises: b7e3c2a91d54
"""

from alembic import op
import sqlalchemy as sa


revision = 'd6a29c4f781e'
down_revision = 'b7e3c2a91d54'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column('bookings', 'address', existing_type=sa.String(length=255),
                    existing_nullable=False, nullable=True)


def downgrade():
    missing_addresses = op.get_bind().execute(
        sa.text("SELECT COUNT(*) FROM bookings WHERE address IS NULL")
    ).scalar()
    if missing_addresses:
        raise RuntimeError("Cannot restore NOT NULL while bookings have no address.")
    op.alter_column('bookings', 'address', existing_type=sa.String(length=255),
                    existing_nullable=True, nullable=False)
