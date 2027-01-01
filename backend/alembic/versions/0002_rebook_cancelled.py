from alembic import op
revision = "0002"
down_revision = "0001"

def upgrade():
    op.drop_constraint("bookings_slot_id_key", "bookings")
    op.execute("CREATE UNIQUE INDEX uq_active_slot ON bookings (slot_id) WHERE status <> 'cancelled'")

def downgrade():
    op.drop_index("uq_active_slot")
    op.create_unique_constraint("bookings_slot_id_key", "bookings", ["slot_id"])
