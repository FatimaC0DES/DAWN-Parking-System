"""Add active status to vehicles

Revision ID: 1f3696c7329c
Revises: 43cf89c06a08
Create Date: 2026-12-15 16:13:09.433929

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '1f3696c7329c'
down_revision = '43cf89c06a08'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('vehicles', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                'is_active',
                sa.Boolean(),
                nullable=False,
                server_default=sa.text('1')
            )
        )

    # ### end Alembic commands ###


def downgrade():
    with op.batch_alter_table('vehicles', schema=None) as batch_op:
        batch_op.drop_column('is_active')

    # ### end Alembic commands ###
