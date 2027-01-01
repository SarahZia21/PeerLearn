from alembic import op
import sqlalchemy as sa
revision = "0003"
down_revision = "0002"

def upgrade():
    op.add_column("availability_slots", sa.Column("deleted", sa.Boolean, nullable=False, server_default=sa.false()))

def downgrade():
    op.drop_column("availability_slots", "deleted")
