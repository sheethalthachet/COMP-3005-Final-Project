-- Sidharth Sajan (101338800)
-- Kishaan, Sheethal: please replace these with your rows in DML.sql.

-- Temporary test rows (password: test123).
-- Load order: DDL.sql, test_users.sql, DML_admin.sql, test_bookings.sql
-- Kishaan: these are test members I made; please replace them with your own rows.
INSERT INTO members (first_name, last_name, date_of_birth, email, password_hash) VALUES
 ('Test', 'Member 1', '2000-01-01', 'member@test.local', 'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a'),
 ('Test', 'Member 2', '1999-05-12', 'member2@test.local', 'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a'),
 ('Test', 'Member 3', '2001-09-30', 'member3@test.local', 'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a');

INSERT INTO trainers (name, email, password_hash, specialty) VALUES
 ('Test Trainer', 'trainer@test.local', 'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Strength'),
 ('Nora Hill',    'nora@test.local',    'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Yoga'),
 ('Omar Ali',     'omar@test.local',    'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Cardio');

INSERT INTO trainer_availability (trainer_id, start_time, end_time) VALUES
 (1, '2026-12-14 08:00', '2026-12-14 18:00'),
 (2, '2026-12-14 08:00', '2026-12-14 18:00'),
 (2, '2026-12-15 08:00', '2026-12-15 18:00');
