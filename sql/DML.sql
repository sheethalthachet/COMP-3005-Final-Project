INSERT INTO trainers (name, email, password_hash, specialty) VALUES
 ('Amara Okafor', 'amara.okafor@club.test', 'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Strength'),
 ('Liam Chen',    'liam.chen@club.test',    'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Yoga'),
 ('Sofia Rossi',  'sofia.rossi@club.test',  'pbkdf2_sha256:600000:63f3d901dabc1b98d89156d0644c9e4e:c6b6fe1ed9a361525cff39d5009e5218e19c5d15326df099978057571ba73b9a', 'Cardio');

INSERT INTO trainer_availability (trainer_id, start_time, end_time) VALUES
 ((SELECT trainer_id FROM trainers WHERE email = 'amara.okafor@club.test'), '2026-12-14 07:00', '2026-12-14 12:00'),
 ((SELECT trainer_id FROM trainers WHERE email = 'amara.okafor@club.test'), '2026-12-15 07:00', '2026-12-15 12:00'),
 ((SELECT trainer_id FROM trainers WHERE email = 'liam.chen@club.test'),    '2026-12-16 08:00', '2026-12-16 13:00');

INSERT INTO group_classes (title, trainer_id, room_id, start_time, end_time, capacity) VALUES
 ('Power Yoga',
  (SELECT trainer_id FROM trainers WHERE email = 'liam.chen@club.test'),
  (SELECT room_id FROM rooms WHERE name = 'Studio A'),
  '2026-12-16 09:00', '2026-12-16 10:00', 2),
 ('Core Circuit',
  (SELECT trainer_id FROM trainers WHERE email = 'sofia.rossi@club.test'),
  (SELECT room_id FROM rooms WHERE name = 'Studio B'),
  '2026-12-16 11:00', '2026-12-16 12:00', 10),
 ('Spin Sprint',
  (SELECT trainer_id FROM trainers WHERE email = 'sofia.rossi@club.test'),
  (SELECT room_id FROM rooms WHERE name = 'Studio B'),
  '2026-12-17 17:00', '2026-12-17 18:00', 15);

INSERT INTO class_enrollments (member_id, class_id) VALUES
 ((SELECT member_id FROM members WHERE email = 'member@test.local'),
  (SELECT class_id FROM group_classes WHERE title = 'Power Yoga')),
 ((SELECT member_id FROM members WHERE email = 'member2@test.local'),
  (SELECT class_id FROM group_classes WHERE title = 'Power Yoga')),
 ((SELECT member_id FROM members WHERE email = 'member3@test.local'),
  (SELECT class_id FROM group_classes WHERE title = 'Core Circuit'));