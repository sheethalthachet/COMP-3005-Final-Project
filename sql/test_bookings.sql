-- Sidharth Sajan (101338800)
-- Sheethal, Kishaan: please replace these with your rows in DML.sql.

-- Temporary bookings for testing.
INSERT INTO group_classes (title, trainer_id, room_id, start_time, end_time, capacity) VALUES
 ('Morning Yoga', 2, 1, '2026-12-14 09:00', '2026-12-14 10:00', 10),
 ('Small Group',  2, 4, '2026-12-14 14:00', '2026-12-14 15:00', 2),
 ('Evening Yoga', 2, 2, '2026-12-15 16:00', '2026-12-15 17:00', 12);

INSERT INTO class_enrollments (member_id, class_id) VALUES (1, 1), (2, 2), (3, 2);

INSERT INTO pt_sessions (member_id, trainer_id, room_id, start_time, end_time) VALUES
 (1, 1, 3, '2026-12-14 11:00', '2026-12-14 12:00'),
 (2, 1, 3, '2026-12-14 13:00', '2026-12-14 14:00'),
 (3, 1, 3, '2026-12-14 16:00', '2026-12-14 17:00');
