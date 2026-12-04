DROP TABLE IF EXISTS invoice_items, payments, invoices, pt_sessions, class_enrollments, group_classes, maintenance_logs, equipment, rooms, admin_staff, trainer_availability, trainers, health_metrics, fitness_goals, members CASCADE;

CREATE TABLE members (
  member_id      SERIAL PRIMARY KEY,
  first_name     VARCHAR(50) NOT NULL,
  last_name      VARCHAR(50) NOT NULL,
  date_of_birth  DATE NOT NULL CHECK (date_of_birth < CURRENT_DATE),
  gender         VARCHAR(20),
  email          VARCHAR(120) UNIQUE NOT NULL,
  password_hash  VARCHAR(255) NOT NULL,
  phone          VARCHAR(20),
  street         VARCHAR(100),
  city           VARCHAR(50),
  postal_code    VARCHAR(10),
  registered_on  DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE fitness_goals (
  goal_id        SERIAL PRIMARY KEY,
  member_id      INT NOT NULL REFERENCES members ON DELETE CASCADE,
  goal_type      VARCHAR(50) NOT NULL CHECK (goal_type IN ('Weight','Body Fat','Heart Rate')),
  target_value   NUMERIC(6,2) NOT NULL CHECK (target_value > 0),
  status         VARCHAR(10) NOT NULL CHECK (status IN ('Active','Achieved','Replaced')),
  set_on         DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE UNIQUE INDEX one_active_goal_per_type
  ON fitness_goals (member_id, goal_type) WHERE status = 'Active';

CREATE TABLE health_metrics (
  member_id      INT REFERENCES members ON DELETE CASCADE,
  recorded_at    TIMESTAMP,
  height_cm      NUMERIC(5,1) CHECK (height_cm > 0),
  weight_kg      NUMERIC(5,1) CHECK (weight_kg > 0),
  body_fat_pct   NUMERIC(4,1) CHECK (body_fat_pct BETWEEN 0 AND 100),
  heart_rate     INT CHECK (heart_rate > 0),
  PRIMARY KEY (member_id, recorded_at)
);

CREATE TABLE trainers (
  trainer_id     SERIAL PRIMARY KEY,
  name           VARCHAR(100) NOT NULL,
  email          VARCHAR(120) UNIQUE NOT NULL,
  password_hash  VARCHAR(255) NOT NULL,
  specialty      VARCHAR(100)
);

CREATE TABLE trainer_availability (
  trainer_id     INT REFERENCES trainers ON DELETE CASCADE,
  start_time     TIMESTAMP,
  end_time       TIMESTAMP NOT NULL,
  PRIMARY KEY (trainer_id, start_time),
  CHECK (end_time > start_time)
);

CREATE TABLE admin_staff (
  admin_id       SERIAL PRIMARY KEY,
  name           VARCHAR(100) NOT NULL,
  email          VARCHAR(120) UNIQUE NOT NULL,
  password_hash  VARCHAR(255) NOT NULL,
  job_title      VARCHAR(100)
);

CREATE TABLE rooms (
  room_id        SERIAL PRIMARY KEY,
  name           VARCHAR(50) NOT NULL,
  room_type      VARCHAR(10) NOT NULL CHECK (room_type IN ('Studio','Training')),
  capacity       INT NOT NULL CHECK (capacity > 0)
);

CREATE TABLE equipment (
  equipment_id   SERIAL PRIMARY KEY,
  room_id        INT NOT NULL REFERENCES rooms,
  name           VARCHAR(100) NOT NULL,
  status         VARCHAR(20) NOT NULL DEFAULT 'Operational'
                 CHECK (status IN ('Operational','Under Repair','Out of Service'))
);

CREATE TABLE maintenance_logs (
  log_id         SERIAL PRIMARY KEY,
  equipment_id   INT NOT NULL REFERENCES equipment,
  admin_id       INT NOT NULL REFERENCES admin_staff,
  reported_at    TIMESTAMP NOT NULL DEFAULT NOW(),
  description    TEXT NOT NULL,
  status         VARCHAR(12) NOT NULL DEFAULT 'Open'
                 CHECK (status IN ('Open','In Progress','Resolved')),
  resolved_at    TIMESTAMP
);

CREATE TABLE group_classes (
  class_id       SERIAL PRIMARY KEY,
  title          VARCHAR(100) NOT NULL,
  trainer_id     INT NOT NULL REFERENCES trainers,
  room_id        INT NOT NULL REFERENCES rooms,
  start_time     TIMESTAMP NOT NULL,
  end_time       TIMESTAMP NOT NULL,
  capacity       INT NOT NULL CHECK (capacity > 0),
  status         VARCHAR(12) NOT NULL DEFAULT 'Scheduled'
                 CHECK (status IN ('Scheduled','Cancelled')),
  CHECK (end_time > start_time)
);

CREATE TABLE class_enrollments (
  member_id      INT REFERENCES members ON DELETE CASCADE,
  class_id       INT REFERENCES group_classes ON DELETE CASCADE,
  enrolled_at    TIMESTAMP NOT NULL DEFAULT NOW(),
  PRIMARY KEY (member_id, class_id)
);

CREATE TABLE pt_sessions (
  session_id     SERIAL PRIMARY KEY,
  member_id      INT NOT NULL REFERENCES members,
  trainer_id     INT NOT NULL REFERENCES trainers,
  room_id        INT NOT NULL REFERENCES rooms,
  start_time     TIMESTAMP NOT NULL,
  end_time       TIMESTAMP NOT NULL,
  status         VARCHAR(12) NOT NULL DEFAULT 'Booked'
                 CHECK (status IN ('Booked','Cancelled','Completed')),
  CHECK (end_time > start_time)
);

CREATE TABLE invoices (
  invoice_id     SERIAL PRIMARY KEY,
  member_id      INT NOT NULL REFERENCES members,
  issued_on      DATE NOT NULL DEFAULT CURRENT_DATE,
  due_on         DATE
);

CREATE TABLE invoice_items (
  invoice_id     INT REFERENCES invoices ON DELETE CASCADE,
  line_no        INT,
  description    VARCHAR(200) NOT NULL,
  item_type      VARCHAR(30) NOT NULL,
  amount         NUMERIC(10,2) NOT NULL CHECK (amount >= 0),
  PRIMARY KEY (invoice_id, line_no)
);

CREATE TABLE payments (
  payment_id     SERIAL PRIMARY KEY,
  invoice_id     INT NOT NULL REFERENCES invoices,
  amount         NUMERIC(10,2) NOT NULL CHECK (amount > 0),
  method         VARCHAR(20) NOT NULL,
  paid_on        TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Sidharth Sajan (101338800): room double-booking trigger.
-- Sheethal: please add your view and index to this file.

-- Blocks double-booking a room.
CREATE OR REPLACE FUNCTION check_room_conflict() RETURNS trigger AS $$
DECLARE
  own_session INT := -1;  -- skip the row being saved
  own_class   INT := -1;
BEGIN
  -- inactive bookings are ignored
  IF TG_TABLE_NAME = 'pt_sessions' THEN
    IF NEW.status <> 'Booked' THEN RETURN NEW; END IF;
    own_session := NEW.session_id;
  ELSE
    IF NEW.status <> 'Scheduled' THEN RETURN NEW; END IF;
    own_class := NEW.class_id;
  END IF;

  -- stops two bookings at the same moment
  PERFORM 1 FROM rooms WHERE room_id = NEW.room_id FOR UPDATE;

  IF EXISTS (SELECT 1 FROM pt_sessions
             WHERE room_id = NEW.room_id AND status = 'Booked'
               AND start_time < NEW.end_time AND end_time > NEW.start_time
               AND session_id <> own_session)
     OR EXISTS (SELECT 1 FROM group_classes
             WHERE room_id = NEW.room_id AND status = 'Scheduled'
               AND start_time < NEW.end_time AND end_time > NEW.start_time
               AND class_id <> own_class)
  THEN
    RAISE EXCEPTION 'Room is already booked for that time';
  END IF;
  RETURN NEW;
END $$ LANGUAGE plpgsql;

-- Applies to PT sessions and classes.
CREATE TRIGGER trg_room_conflict_pt BEFORE INSERT OR UPDATE ON pt_sessions
FOR EACH ROW EXECUTE FUNCTION check_room_conflict();

CREATE TRIGGER trg_room_conflict_class BEFORE INSERT OR UPDATE ON group_classes
FOR EACH ROW EXECUTE FUNCTION check_room_conflict();

CREATE VIEW v_trainer_schedule AS
  SELECT trainer_id, 'PT Session' AS kind, start_time, end_time, room_id
  FROM pt_sessions WHERE status = 'Booked'
  UNION ALL
  SELECT trainer_id, 'Group Class', start_time, end_time, room_id
  FROM group_classes WHERE status = 'Scheduled';

CREATE INDEX idx_pt_trainer_time ON pt_sessions (trainer_id, start_time);
