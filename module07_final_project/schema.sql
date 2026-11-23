-- Next Step Studio: schema.sql
-- Safe to run on every startup: CREATE TABLE IF NOT EXISTS and INSERT OR IGNORE.

CREATE TABLE IF NOT EXISTS programs (
    program_id  TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    stage       TEXT NOT NULL,
    description TEXT NOT NULL,
    weeks       INTEGER NOT NULL,
    price       REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    session_id  TEXT PRIMARY KEY,
    program_id  TEXT NOT NULL,
    coach       TEXT NOT NULL,
    start_time  TEXT NOT NULL,
    seats_open  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS exercises (
    exercise_id TEXT PRIMARY KEY,
    kind        TEXT NOT NULL,
    stage       TEXT NOT NULL,
    title       TEXT NOT NULL,
    minutes     INTEGER NOT NULL,
    prompt      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id  TEXT PRIMARY KEY,
    client      TEXT NOT NULL,
    session_id  TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'confirmed'
);

-- No sample rows: requests appear only when the agent files them.
CREATE TABLE IF NOT EXISTS change_requests (
    number      INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id  TEXT NOT NULL,
    new_value   TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO programs (program_id, name, stage, description, weeks, price) VALUES
    ('P1', 'Spark',       'Exploring', 'Low pressure curiosity builder. No decisions, just noticing what lights you up.', 2, 49.00),
    ('P2', 'Focus',       'Narrowing', 'Turn a pile of interests into two or three real directions to test.',            4, 89.00),
    ('P3', 'Map',         'Planning',  'Build a simple one year plan with small steps and a backup plan.',               4, 129.00),
    ('P4', 'Launch',      'Launching', 'Accountability coaching for applications, interviews, and first moves.',         6, 149.00),
    ('P5', 'Second Look', 'Planning',  'A short review of a plan you already have, for when your direction is changing.', 2, 59.00);

INSERT OR IGNORE INTO sessions (session_id, program_id, coach, start_time, seats_open) VALUES
    ('S101', 'P1', 'Maya',   '2026-12-07 18:00', 6),
    ('S102', 'P1', 'Maya',   '2026-12-14 18:00', 0),
    ('S201', 'P2', 'Jordan', '2026-12-08 17:30', 4),
    ('S202', 'P2', 'Jordan', '2026-12-15 17:30', 3),
    ('S301', 'P3', 'Priya',  '2026-12-09 19:00', 5),
    ('S302', 'P5', 'Priya',  '2026-12-11 19:00', 3),
    ('S401', 'P4', 'Marcus', '2026-12-10 18:30', 2);

INSERT OR IGNORE INTO exercises (exercise_id, kind, stage, title, minutes, prompt) VALUES
    ('E1', 'activity', 'Exploring', 'Lost track of time', 5,  'Think of a moment you lost track of time. What were you doing, and who was there?'),
    ('E2', 'activity', 'Exploring', 'Curiosity list',     5,  'List five things you looked up or watched just because you were curious.'),
    ('E3', 'activity', 'Narrowing', 'Energy audit',       10, 'For one week, mark each activity as giving or draining energy. Look for patterns.'),
    ('E4', 'activity', 'Narrowing', 'Three tiny tests',   10, 'Pick three directions and design a one hour test for each.'),
    ('E5', 'activity', 'Planning',  'Ninety day step',    10, 'Write one small step you can finish in 90 days and what could get in the way.'),
    ('E6', 'activity', 'Launching', 'First message',      10, 'Draft a short message to one person who works in a field you are curious about.'),
    ('L1', 'line',     'Any',       'Honest and calm',    1,  'I am still exploring, and I am working on figuring it out. Ask me again in a few months.'),
    ('L2', 'line',     'Any',       'Curious and light',  1,  'Right now I am trying a few different things to see what fits. What would you pick?'),
    ('L3', 'line',     'Any',       'Direct and warm',    1,  'I do not have the full plan yet, and that is okay. I am taking it one step at a time.');

INSERT OR IGNORE INTO bookings (booking_id, client, session_id, status) VALUES
    ('B101', 'Sam Rivera',  'S101', 'confirmed'),
    ('B102', 'Dana Cruz',   'S201', 'confirmed'),
    ('B103', 'Lee Park',    'S301', 'confirmed'),
    ('B104', 'Ava Kim',     'S202', 'confirmed'),
    ('B105', 'Omar Haddad', 'S401', 'confirmed');
