from alembic import op
revision = "0001"
down_revision = None

UP = [
"""CREATE TABLE subjects (
	id SERIAL NOT NULL, 
	code VARCHAR(20) NOT NULL, 
	name VARCHAR NOT NULL, 
	PRIMARY KEY (id)
)""",
"""CREATE UNIQUE INDEX ix_subjects_code ON subjects (code)""",
"""CREATE TABLE users (
	id SERIAL NOT NULL, 
	name VARCHAR NOT NULL, 
	email VARCHAR NOT NULL, 
	password_hash VARCHAR NOT NULL, 
	role VARCHAR NOT NULL, 
	active BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	CHECK (role in ('student','tutor','admin'))
)""",
"""CREATE UNIQUE INDEX ix_users_email ON users (email)""",
"""CREATE TABLE tutor_profiles (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	bio VARCHAR NOT NULL, 
	semester INTEGER NOT NULL, 
	approved BOOLEAN NOT NULL, 
	rating DOUBLE PRECISION NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (user_id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
)""",
"""CREATE TABLE availability_slots (
	id SERIAL NOT NULL, 
	tutor_id INTEGER NOT NULL, 
	start_time TIMESTAMP WITH TIME ZONE NOT NULL, 
	end_time TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CHECK (end_time > start_time), 
	FOREIGN KEY(tutor_id) REFERENCES tutor_profiles (id) ON DELETE CASCADE
)""",
"""CREATE INDEX ix_availability_slots_tutor_id ON availability_slots (tutor_id)""",
"""CREATE TABLE tutor_subjects (
	tutor_id INTEGER NOT NULL, 
	subject_id INTEGER NOT NULL, 
	PRIMARY KEY (tutor_id, subject_id), 
	FOREIGN KEY(tutor_id) REFERENCES tutor_profiles (id) ON DELETE CASCADE, 
	FOREIGN KEY(subject_id) REFERENCES subjects (id) ON DELETE RESTRICT
)""",
"""CREATE TABLE bookings (
	id SERIAL NOT NULL, 
	student_id INTEGER NOT NULL, 
	slot_id INTEGER NOT NULL, 
	subject_id INTEGER NOT NULL, 
	status VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	CHECK (status in ('pending','confirmed','completed','cancelled')), 
	FOREIGN KEY(student_id) REFERENCES users (id) ON DELETE RESTRICT, 
	UNIQUE (slot_id), 
	FOREIGN KEY(slot_id) REFERENCES availability_slots (id) ON DELETE RESTRICT, 
	FOREIGN KEY(subject_id) REFERENCES subjects (id) ON DELETE RESTRICT
)""",
"""CREATE INDEX ix_bookings_status ON bookings (status)""",
"""CREATE TABLE reviews (
	id SERIAL NOT NULL, 
	booking_id INTEGER NOT NULL, 
	rating INTEGER NOT NULL, 
	comment VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	CHECK (rating between 1 and 5), 
	UNIQUE (booking_id), 
	FOREIGN KEY(booking_id) REFERENCES bookings (id) ON DELETE CASCADE
)""",
]

def upgrade():
    for s in UP: op.execute(s)

def downgrade():
    for t in ['reviews', 'bookings', 'tutor_subjects', 'availability_slots', 'tutor_profiles', 'users', 'subjects']: op.execute(f"DROP TABLE {t}")
