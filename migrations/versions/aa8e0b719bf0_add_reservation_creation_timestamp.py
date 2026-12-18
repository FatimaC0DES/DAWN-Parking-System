"""Add reservation creation timestamp

Revision ID: aa8e0b719bf0
Revises: 1f3696c7329c
Create Date: 2026-12-18 17:42:18.340900

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'aa8e0b719bf0'
down_revision = '1f3696c7329c'
branch_labels = None
depends_on = None


def upgrade():
    # Add created_at temporarily as nullable
    with op.batch_alter_table('reservations', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('created_at', sa.DateTime(), nullable=True)
        )

    # Give existing reservations a creation timestamp
    op.execute(
        "UPDATE reservations SET created_at = CURRENT_TIMESTAMP "
        "WHERE created_at IS NULL"
    )

    # Make created_at required
    with op.batch_alter_table('reservations', schema=None) as batch_op:
        batch_op.alter_column(
            'created_at',
            existing_type=sa.DateTime(),
            nullable=False
        )


def downgrade():
    with op.batch_alter_table('reservations', schema=None) as batch_op:
        batch_op.drop_column('created_at')
