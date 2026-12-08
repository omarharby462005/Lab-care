"""Add secondary booking phone

Revision ID: b7e3c2a91d54
Revises: a2b0444679fd
"""

from alembic import op
import sqlalchemy as sa


revision = 'b7e3c2a91d54'
down_revision = 'a2b0444679fd'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('bookings', sa.Column('secondary_phone_number', sa.String(length=50), nullable=True))


def downgrade():
    op.drop_column('bookings', 'secondary_phone_number')
