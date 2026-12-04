INSERT INTO trainers (name, email, password_hash, specialty) VALUES
('Cole Palmer', 'cole.palmer@gmail.com', 'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Strength'),
 ('Lamine Yamal',    'lamine.yamal@gmail.com',    'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Yoga'),
 ('Hugo Ekitike',  'hugo.ekitike@gmail.com',  'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Cardio');

 INSERT INTO members (first_name, last_name, date_of_birth, email, password_hash) VALUES
 ('Jon', 'Snow', '2000-01-01', 'jonsnow@gmail.com', 'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a'),
 ('Jamie', 'Lannister', '1999-05-12', 'jamielannister@gmail.com', 'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a'),
 ('Rob', 'Stark', '2001-09-30', 'robstark@gmail.com', 'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a');

 -- Admin staff (password: test123).
INSERT INTO admin_staff (admin_id, name, email, password_hash, job_title) VALUES
 (1, 'Sidharth Sajan', 'sidsajan@gmail.com',  'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Facility Manager'),
 (2, 'Kishaan Gidda',     'kishaangidda@gmail.com', 'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Operations Manager'),
 (3, 'Sheethal Thachet',       'sheethalthachet@gmail.com',   'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Billing Coordinator');

INSERT INTO rooms (room_id, name, room_type, capacity) VALUES
 (1, 'Studio A',   'Studio',   20),
 (2, 'Studio B',   'Studio',   15),
 (3, 'Training A', 'Training', 4),
 (4, 'Training B', 'Training', 2);

INSERT INTO equipment (equipment_id, room_id, name, status) VALUES
 (1, 3, 'Treadmill',      'Operational'),
 (2, 3, 'Bench Press',    'Under Repair'),
 (3, 4, 'Rowing Machine', 'Operational'),
 (4, 1, 'Speaker System', 'Operational');

INSERT INTO maintenance_logs (log_id, equipment_id, admin_id, reported_at, description, status, resolved_at) VALUES
 (1, 2, 1, '2026-12-01 09:00', 'Bench padding is torn', 'Open',     NULL),
 (2, 1, 1, '2026-11-10 14:00', 'Belt is slipping',    'Resolved', '2026-11-12 10:00'),
 (3, 3, 3, '2026-11-18 16:30', 'Screen not working',  'Resolved', '2026-11-20 11:00');

INSERT INTO invoices (invoice_id, member_id, issued_on, due_on) VALUES
 (1, 1, '2026-11-01', '2026-12-01'),
 (2, 2, '2026-11-15', '2026-12-15'),
 (3, 3, '2026-11-20', '2026-12-20');

INSERT INTO invoice_items (invoice_id, line_no, description, item_type, amount) VALUES
 (1, 1, 'Monthly membership', 'Membership', 50.00),
 (1, 2, 'Personal training',  'PT Session', 60.00),
 (2, 1, 'Monthly membership', 'Membership', 50.00),
 (3, 1, 'Yoga class',         'Class',      20.00);

-- Invoices: 1 paid, 2 partly paid, 3 unpaid.
INSERT INTO payments (payment_id, invoice_id, amount, method, paid_on) VALUES
 (1, 1, 50.00, 'Card', '2026-11-02 10:00'),
 (2, 1, 60.00, 'Card', '2026-11-05 10:00'),
 (3, 2, 25.00, 'Cash', '2026-11-16 12:00');

-- Reset ID counters so new rows don't clash.
SELECT setval(pg_get_serial_sequence('admin_staff', 'admin_id'), 3);
SELECT setval(pg_get_serial_sequence('rooms', 'room_id'), 4);
SELECT setval(pg_get_serial_sequence('equipment', 'equipment_id'), 4);
SELECT setval(pg_get_serial_sequence('maintenance_logs', 'log_id'), 3);
SELECT setval(pg_get_serial_sequence('invoices', 'invoice_id'), 3);
SELECT setval(pg_get_serial_sequence('payments', 'payment_id'), 3);

INSERT INTO trainer_availability (trainer_id, start_time, end_time) VALUES
 ((SELECT trainer_id FROM trainers WHERE email = 'cole.palmer@gmail.com'), '2026-12-14 07:00', '2026-12-14 12:00'),
 ((SELECT trainer_id FROM trainers WHERE email = 'cole.palmer@gmail.com'), '2026-12-15 07:00', '2026-12-15 12:00'),
 ((SELECT trainer_id FROM trainers WHERE email = 'lamine.yamal@gmail.com'),    '2026-12-16 08:00', '2026-12-16 13:00');

INSERT INTO group_classes (title, trainer_id, room_id, start_time, end_time, capacity) VALUES
 ('Power Yoga',
  (SELECT trainer_id FROM trainers WHERE email = 'lamine.yamal@gmail.com'),
  (SELECT room_id FROM rooms WHERE name = 'Studio A'),
  '2026-12-16 09:00', '2026-12-16 10:00', 2),
 ('Core Circuit',
  (SELECT trainer_id FROM trainers WHERE email = 'hugo.ekitike@gmail.com'),
  (SELECT room_id FROM rooms WHERE name = 'Studio B'),
  '2026-12-16 11:00', '2026-12-16 12:00', 10),
 ('Spin Sprint',
  (SELECT trainer_id FROM trainers WHERE email = 'hugo.ekitike@gmail.com'),
  (SELECT room_id FROM rooms WHERE name = 'Studio B'),
  '2026-12-17 17:00', '2026-12-17 18:00', 15);

INSERT INTO class_enrollments (member_id, class_id) VALUES
 ((SELECT member_id FROM members WHERE email = 'jonsnow@gmail.com'),
  (SELECT class_id FROM group_classes WHERE title = 'Power Yoga')),
 ((SELECT member_id FROM members WHERE email = 'jamielannister@gmail.com'),
  (SELECT class_id FROM group_classes WHERE title = 'Power Yoga')),
 ((SELECT member_id FROM members WHERE email = 'robstark@gmail.com'),
  (SELECT class_id FROM group_classes WHERE title = 'Core Circuit'));