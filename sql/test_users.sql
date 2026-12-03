-- Sidharth Sajan (101338800)
-- Next: everyone can load this to try logins until DML.sql is ready (password for all three: test123).

-- One local test user per role.
INSERT INTO members (first_name, last_name, date_of_birth, email, password_hash) VALUES
 ('Test', 'Member', '2000-01-01', 'member@test.local',
  'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a');
INSERT INTO trainers (name, email, password_hash) VALUES
 ('Test Trainer', 'trainer@test.local',
  'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a');
INSERT INTO admin_staff (name, email, password_hash) VALUES
 ('Test Admin', 'admin@test.local',
  'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a');
