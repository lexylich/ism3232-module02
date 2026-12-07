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

-- Exercises and advice are read only reference data, so they are rebuilt on
-- every start. That lets new columns and wording show up without a reset.
DROP TABLE IF EXISTS exercises;
CREATE TABLE exercises (
    exercise_id TEXT PRIMARY KEY,
    kind        TEXT NOT NULL,
    stage       TEXT NOT NULL,
    title       TEXT NOT NULL,
    minutes     INTEGER NOT NULL,
    prompt      TEXT NOT NULL,
    steps       TEXT NOT NULL DEFAULT '',
    why         TEXT NOT NULL DEFAULT '',
    notice      TEXT NOT NULL DEFAULT ''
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
    ('S101', 'P1', 'Lexy', '2026-12-07 18:00', 6),
    ('S102', 'P1', 'Lexy', '2026-12-14 18:00', 0),
    ('S201', 'P2', 'Lexy', '2026-12-08 17:30', 4),
    ('S202', 'P2', 'Lexy', '2026-12-15 17:30', 3),
    ('S301', 'P3', 'Lexy', '2026-12-09 19:00', 5),
    ('S302', 'P5', 'Lexy', '2026-12-11 19:00', 3),
    ('S401', 'P4', 'Lexy', '2026-12-10 18:30', 2);

INSERT INTO exercises (exercise_id, kind, stage, title, minutes, prompt, steps, why, notice) VALUES
    ('E1', 'activity', 'Exploring', 'Lost track of time', 5, 'Think of a moment you lost track of time. What were you doing, and who was there?', '1. Set a five minute timer. 2. Write the moment in two or three sentences. 3. Circle the words that describe what you were doing and who was there.', 'Losing track of time usually means the task matched your attention and skills. It is a clue, not an answer.', 'Do the circled words show up in more than one memory?'),
    ('E2', 'activity', 'Exploring', 'Curiosity list', 5, 'List five things you looked up or watched just because you were curious.', '1. Open your search or watch history. 2. Copy five things you looked at only because you were curious. 3. Put a star next to any you would look up again tomorrow.', 'Curiosity you did not have to force points toward subjects worth testing.', 'Are two or three of them about the same kind of thing?'),
    ('E3', 'activity', 'Narrowing', 'Energy audit', 10, 'For one week, mark each activity as giving or draining energy. Look for patterns.', '1. Make two columns, gives energy and drains energy. 2. After each activity this week, add it to a column. 3. On day seven, look for the pattern.', 'Your energy is data. It shows what fits you better than what sounds impressive.', 'Is it the topic, the people, or the setting that changes how you feel?'),
    ('E4', 'activity', 'Narrowing', 'Three tiny tests', 10, 'Pick three directions and design a one hour test for each.', '1. Name three directions. 2. For each, design a one hour test, like watching a talk, reading about a day in that job, or messaging one person. 3. Do one test this week.', 'A one hour test costs almost nothing and teaches you more than thinking about it.', 'Did you want to keep going when the hour was up?'),
    ('E5', 'activity', 'Planning', 'Ninety day step', 10, 'Write one small step you can finish in 90 days and what could get in the way.', '1. Write one step you can finish in 90 days. 2. Write what could get in the way. 3. Write one thing you will do about each obstacle.', 'A small dated step turns a vague plan into something you can start. Naming obstacles early makes them smaller.', 'Does the step feel doable, or does it need to be smaller?'),
    ('E6', 'activity', 'Launching', 'First message', 10, 'Draft a short message to one person who works in a field you are curious about.', '1. Pick one person who works in a field you are curious about. 2. Write three sentences: who you are, what you are curious about, one question. 3. Send it or save it as a draft.', 'Most people like being asked about their work. One real reply beats hours of guessing.', 'How did it feel to write it, and does the draft sound like you?'),
    ('L1', 'line',     'Any',       'Honest and calm',    1,  'I am still exploring, and I am working on figuring it out. Ask me again in a few months.', '', '', ''),
    ('L2', 'line',     'Any',       'Curious and light',  1,  'Right now I am trying a few different things to see what fits. What would you pick?', '', '', ''),
    ('L3', 'line',     'Any',       'Direct and warm',    1,  'I do not have the full plan yet, and that is okay. I am taking it one step at a time.', '', '', '');

INSERT OR IGNORE INTO bookings (booking_id, client, session_id, status) VALUES
    ('B101', 'Joe Shmoe',  'S101', 'confirmed'),
    ('B102', 'Jane Doe',   'S201', 'confirmed'),
    ('B103', 'Flo Snow',    'S301', 'confirmed'),
    ('B104', 'Moe Bro',     'S202', 'confirmed'),
    ('B105', 'Bo Crow', 'S401', 'confirmed');

-- Check ins for the weekly try. A client's check in waits in change_requests
-- as "try:helped" or "try:did not help" until staff approve it. No sample rows.
CREATE TABLE IF NOT EXISTS tries (
    number      INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id  TEXT NOT NULL,
    exercise_id TEXT NOT NULL,
    result      TEXT NOT NULL CHECK (result IN ('helped', 'did not help'))
);

-- Gentle advice for common worries. Read only. Topics: major, behind, family,
-- fear, interests, money, motivation, options.
DROP TABLE IF EXISTS advice;
CREATE TABLE advice (
    advice_id TEXT PRIMARY KEY,
    topic     TEXT NOT NULL,
    title     TEXT NOT NULL,
    tip       TEXT NOT NULL,
    try_this  TEXT NOT NULL DEFAULT '',
    ask_sunny TEXT NOT NULL DEFAULT ''
);

INSERT INTO advice (advice_id, topic, title, tip, try_this, ask_sunny) VALUES
    ('A01', 'major', 'Separate the subject from the major', 'Ask which part you dislike: the topic, the way it is taught, or the work itself. Each answer points somewhere different.', 'Write down the last three things you did for the major. Next to each, write liked it, neutral, or disliked it.', 'Which part of my major do I dislike most?'),
    ('A02', 'major', 'Keep the useful parts', 'List the skills you are building that would still help in other directions, like writing, analysis, or working with people.', 'Make a list of five skills from your classes. Circle the ones you would want in any job.', 'What skills could I take into another field?'),
    ('A03', 'major', 'Talk before you switch', 'Before changing anything, talk to your academic advisor and to one person who works in a field you are curious about.', 'Book a 15 minute meeting with your advisor and bring two questions.', 'What should I ask my advisor before changing majors?'),
    ('A04', 'behind', 'Comparison hides the whole story', 'You only see the parts of other people''s plans that they share. Their plan does not tell you whether it fits you.', 'Unfollow or mute one account that makes you feel behind, just for this week.', 'Why do I feel behind everyone else?'),
    ('A05', 'behind', 'Shrink the finish line', 'Instead of asking what you will do for the rest of your life, pick one thing to learn or try in the next month.', 'Write one thing to learn or try this month and put it in your calendar.', 'Can you help me pick one small thing for this month?'),
    ('A06', 'behind', 'Name your own pace', 'Write down what a good year would look like in your own words, not on anyone else''s timeline.', 'Finish this sentence in your own words: a good year for me looks like...', 'What would a good year look like for me?'),
    ('A07', 'family', 'Prepare one calm line', 'One short, honest answer takes pressure off. You can say you are exploring and will share more when you know more.', 'Write your one calm line and say it out loud once so it feels natural.', 'Can you help me answer when my family asks what I am doing?'),
    ('A08', 'family', 'Listen for the worry', 'Pressure often comes from care or worry. Asking what they are worried about can turn a lecture into a conversation.', 'The next time someone asks, reply with: what are you most worried about?', 'How do I talk to my family about their worries?'),
    ('A09', 'family', 'Share one small step', 'Tell them one thing you are trying this month instead of a whole plan.', 'Pick one small thing you are doing this month and plan when you will mention it.', 'What small step could I share with my family?'),
    ('A10', 'fear', 'Test before you commit', 'Many choices can start as a small test, like a class, an hour of shadowing, or one conversation, before they become a big decision.', 'Name one decision you are stuck on and write the smallest test that would teach you something.', 'What is a small test for a big decision?'),
    ('A11', 'fear', 'Ask what you would try if it could not fail', 'Write the answer down and look at what it says about what you want.', 'Set a five minute timer and write your answer without editing.', 'What would I try if I knew I could not fail?'),
    ('A12', 'fear', 'Write the worst case and the fix', 'Naming the worst case and one way you would handle it often makes it feel smaller.', 'Write the worst case, then one thing you would do if it happened.', 'How do I make a big fear feel smaller?'),
    ('A13', 'interests', 'Follow small sparks', 'Notice what you read, watch, or look up without being asked. Write down three things this week.', 'Keep a note on your phone this week and add anything you looked up for fun.', 'How do I notice what I am interested in?'),
    ('A14', 'interests', 'Ask people close to you', 'Ask two people what they see you doing when you are at your best. Look for words that repeat.', 'Text two people: what do you see me doing when I am at my best?', 'What should I ask people about my strengths?'),
    ('A15', 'interests', 'Try something for one hour', 'Pick something you have only been curious about and give it one hour. You are collecting information, not choosing.', 'Pick one thing and schedule one hour for it before Sunday.', 'What could I try for one hour this week?'),
    ('A16', 'money', 'Separate must haves from nice to haves', 'Write what you need to live comfortably and what would just be nice. It makes choices clearer than one number does.', 'Make two lists, what I need and what would be nice, and put a rough number next to each.', 'How do I think about money and my career?'),
    ('A17', 'money', 'Ask people in the field', 'Ask someone who works in a field you like what the work and the pay are really like. Your campus career office can help you find someone.', 'Ask your campus career office for one person to talk to, then send one message.', 'How do I find out what a job really pays?'),
    ('A18', 'money', 'Plan for steps, not forever', 'You can pick a first step that pays the bills while you keep exploring.', 'Write one job or income step for the next six months that you could stand doing while you keep exploring.', 'What is a first step that pays the bills?'),
    ('A19', 'motivation', 'Make it tiny', 'Choose a step so small it feels almost silly, like ten minutes, and do only that.', 'Set a ten minute timer and start. You are allowed to stop when it rings.', 'I cannot get started. What is the smallest step?'),
    ('A20', 'motivation', 'Pick a time and a place', 'Decide when and where you will do it. A plan for when works better than waiting for energy.', 'Write when and where you will do it, like Tuesday at 4 at the library.', 'How do I stick to a plan?'),
    ('A21', 'motivation', 'Tell one person', 'Tell someone your small step and check in with them once this week.', 'Send a text that says: this week I am going to do this small thing.', 'Who should I tell about my plan?'),
    ('A22', 'motivation', 'If it lasts, get support', 'If you feel low most days for weeks, a campus counselor or a doctor can help. Asking is not a failure.', 'Look up your campus counseling center hours and save the number in your phone.', 'I have felt low for weeks. Who can I talk to?'),
    ('A23', 'options', 'Pick two, not ten', 'Choose the two options that excite you most and set the rest aside for now.', 'List every option, star the two that excite you most, and set the others aside for now.', 'I have too many options. How do I narrow them down?'),
    ('A24', 'options', 'Test each for a week', 'Spend a small amount of time on each and notice which one you want to keep going with.', 'Give each option two hours this week and write one line about how you felt after each.', 'How do I test two options fairly?'),
    ('A25', 'options', 'Allow more than one path', 'Choosing one direction now does not stop you from adding another later.', 'Write down the second path you might want later so it feels saved, not lost.', 'Can I pick more than one direction?');

-- One follow up question per advice topic, so the chat keeps going after the tips.
DROP TABLE IF EXISTS follow_ups;
CREATE TABLE follow_ups (
    topic    TEXT PRIMARY KEY,
    question TEXT NOT NULL,
    next_question TEXT NOT NULL
);

INSERT INTO follow_ups (topic, question, next_question) VALUES
    ('major', 'What is one class or project in your major that you did not mind?', 'Does that part involve working with people, numbers, or ideas?'),
    ('behind', 'Who are you comparing yourself to, and what do they have that you want?', 'If you took their timeline away, what is one thing you would still want this year?'),
    ('family', 'What does your family usually say when they ask about your plans, and how does it make you feel?', 'What do you think they are most worried about?'),
    ('fear', 'What is the choice you are afraid of getting wrong?', 'What is the smallest test you could run on it this month?'),
    ('interests', 'What did you last lose an hour to, just because you wanted to?', 'What did you enjoy most about it: learning, making, or helping?'),
    ('money', 'Roughly how much money do you need to feel okay?', 'Which field have you wondered about that you could ask someone about?'),
    ('motivation', 'What is one thing you have been putting off, and what makes it feel heavy?', 'Could you do ten minutes of it tomorrow? When exactly?'),
    ('options', 'Which options are on your list right now?', 'Which two make you feel the most excited, not just the most sensible?');

-- Notes on common majors for the get_major_info tool. Rebuilt on every start.
DROP TABLE IF EXISTS major_info;
CREATE TABLE major_info (
    name     TEXT PRIMARY KEY,
    keywords TEXT NOT NULL,
    verdict  TEXT NOT NULL,
    jobs     TEXT NOT NULL,
    skills   TEXT NOT NULL,
    moves    TEXT NOT NULL
);

INSERT INTO major_info (name, keywords, verdict, jobs, skills, moves) VALUES
    ('Business Analytics and Information Systems', 'business analytics|information system|information tech|management information|bais|\bmis\b|\bism\b', 'Business Analytics and Information Systems is a strong major. It combines business knowledge with technology and data, and almost every industry needs people who can do both.', 'business analyst, data analyst, systems analyst, IT consultant, product analyst, business intelligence analyst, technology project coordinator, ERP or CRM analyst, and cybersecurity analyst if you add a security focus', 'SQL and Excel, a dashboard tool like Tableau or Power BI, some Python, project management basics, and explaining data to people who are not technical', 'look for an analytics or IT internship, build one small project on a real dataset, join a student group that works with data or technology, and ask your advisor which certifications fit'),
    ('Cybersecurity', 'cyber security|cybersecurity|infosec|information security', 'Cybersecurity is a strong major. Organizations of every size need people who protect their systems and data, and the field keeps growing.', 'security analyst, SOC analyst, incident responder, IT auditor, GRC (governance, risk and compliance) analyst, penetration tester, security consultant, and cyber or intelligence roles with government agencies', 'networking basics, Linux, scripting in Python, knowing risk and compliance frameworks, and writing clear reports', 'work toward an entry certification like Security+, try capture the flag challenges, join a cybersecurity club, and look for internships with companies, local government, or federal agencies'),
    ('Computer Science', 'computer science|comp sci|software engineer|\bcs major', 'Computer Science is a strong major. It teaches you to build things and to solve problems, and those skills move across many industries.', 'software developer, web developer, mobile app developer, data engineer, machine learning engineer, QA engineer, DevOps engineer, and technical product roles', 'data structures, one language you know well, Git, building and deploying a project, and reading other people''s code', 'build and publish two projects, apply for internships early, practice interview problems a little each week, and contribute to a small open source project'),
    ('Finance', 'finance|investing|investment', 'Finance is a strong major. It gives you a clear path into banking, corporate finance, and planning, and the skills carry into almost any business.', 'financial analyst, corporate finance associate, investment banking analyst, credit analyst, risk analyst, financial planner, and wealth management associate', 'Excel modeling, accounting basics, valuation, presenting numbers clearly, and good judgment about ethics', 'join an investing club, build a simple company model, look for finance internships, and ask about entry exams like the SIE as you get closer to graduating'),
    ('Accounting', 'accounting|accountant|\bcpa\b', 'Accounting is a strong major. It leads to steady, in demand work, and it gives you a deep understanding of how businesses really run.', 'staff accountant, auditor, tax associate, forensic accountant, cost accountant, financial analyst, and later controller', 'GAAP, Excel, accounting software like QuickBooks, attention to detail, and clear communication', 'ask your advisor about CPA requirements early, look for internships with accounting firms, and practice with accounting software'),
    ('Marketing', 'marketing|advertising|branding', 'Marketing is a strong major. Every business needs customers, and marketing mixes creativity with data.', 'marketing coordinator, digital marketing specialist, social media manager, SEO specialist, content strategist, market research analyst, brand manager, and sales or account roles', 'writing, analytics, basic design, understanding customers, and testing campaigns', 'run a small campaign for a club, build a simple portfolio, learn Google Analytics, and look for a marketing internship'),
    ('Economics', 'economics|econ major|\becon\b', 'Economics is a strong major. It teaches you to think about incentives and data, which employers value in many fields.', 'economic analyst, data analyst, consultant, policy analyst, research assistant, banker, and market researcher', 'statistics, Excel plus R or Python, clear writing, and explaining a model in plain words', 'take a statistics or data course, find a research assistant role, and look at analyst internships'),
    ('Psychology', 'psychology|psych major', 'Psychology is a strong major. It teaches you about people and research, and you can use it in many directions.', 'HR specialist, recruiter, user researcher, market researcher, case manager, social services roles, and counselor or therapist after graduate school', 'research methods, statistics, listening, writing, and ethics', 'join a research lab, volunteer with people, and ask professors which paths need graduate school'),
    ('Biology', 'biology|biological|biomedical', 'Biology is a strong major. It opens the door to research, health, and environmental work.', 'lab technician, research assistant, environmental scientist, public health roles, biotech quality roles, science writer, and health careers like medicine, PA, or pharmacy after more school', 'lab techniques, statistics, scientific writing, and data analysis', 'get into a research lab, shadow a professional, and ask your advisor which courses your goal requires'),
    ('Nursing', 'nursing|\bnurse\b', 'Nursing is a strong major. The need for nurses is steady, and you can move into many different specialties.', 'registered nurse, then specialties like ICU, emergency, pediatrics, or labor and delivery, and later nurse practitioner, nurse educator, case manager, or nursing informatics', 'clinical judgment, communication, staying calm under pressure, and teamwork', 'make the most of clinical rotations, ask to shadow different units, and plan early for the licensing exam'),
    ('Engineering', 'engineering|engineer', 'Engineering is a strong major. It builds problem solving skills that employers respect.', 'design engineer, test engineer, manufacturing engineer, project engineer, field engineer, and technical sales engineer, depending on your discipline', 'math, CAD or simulation tools, teamwork, and technical writing', 'join a design team, look for a co op or internship, and ask about the FE exam'),
    ('Communications', 'communications|communication major|public relations|journalism|\bpr\b', 'Communications is a strong major. Clear writing and speaking are useful in every industry.', 'public relations specialist, communications coordinator, content creator, corporate communications, social media manager, event planner, and journalist', 'writing, speaking, editing, and thinking about your audience', 'build a portfolio, write or produce for student media, and look for a communications internship'),
    ('Education', 'education|teaching|\bteacher\b', 'Education is a strong major. Good teachers matter, and the skills also work in training and program roles.', 'teacher, tutor, instructional designer, corporate trainer, education program coordinator, and school counselor after graduate school', 'explaining ideas simply, patience, planning lessons, and managing a group', 'volunteer or tutor, observe different classrooms, and ask about certification requirements early'),
    ('Political Science and International Relations', 'political science|poli sci|international relations|government major|public policy', 'Political Science and International Relations is a strong major. It builds research and writing skills for public service and many other fields.', 'policy analyst, legislative aide, campaign staff, intelligence analyst, program officer at a nonprofit, foreign service (very competitive), and lawyer after law school', 'research, writing, public speaking, and a second language if you can', 'look for internships with local government, learn a language, and join debate or Model UN'),
    ('Criminology', 'criminology|criminal justice', 'Criminology is a strong major. It leads to public safety, legal, and analysis roles.', 'crime analyst, victim advocate, probation officer, paralegal, court administrator, and local or federal law enforcement roles', 'research methods, writing, communication, and understanding the justice system', 'look for internships with courts or public agencies, and learn data skills for crime analysis'),
    ('Business Administration', 'business|management|entrepreneur', 'Business is a strong major because it is flexible. It prepares you for many industries and for starting your own thing someday.', 'operations coordinator, project manager, sales representative, account manager, business development representative, HR coordinator, and management trainee', 'communication, spreadsheets, leading a small team, basic finance, and negotiation', 'get an internship, lead something in a student group, pick a focus like marketing, analytics, or finance, and talk to alumni about their paths');

-- What to work on each week of a program, for the get_session_plan tool.
DROP TABLE IF EXISTS plan_weeks;
CREATE TABLE plan_weeks (
    program_id TEXT NOT NULL,
    week       INTEGER NOT NULL,
    focus      TEXT NOT NULL,
    learn      TEXT NOT NULL,
    PRIMARY KEY (program_id, week)
);

INSERT INTO plan_weeks (program_id, week, focus, learn) VALUES
    ('P1', 1, 'Notice what lights you up', 'Keep a short list of moments when you lose track of time. Try the Lost track of time and Curiosity list exercises.'),
    ('P1', 2, 'Look for the pattern', 'Read your list back and circle words that repeat. Pick two things to test next, with no pressure to decide.'),
    ('P2', 1, 'Collect your interests', 'Write down every interest and strength you have without judging. Ask two people what they see you doing at your best.'),
    ('P2', 2, 'Audit your energy', 'Track what gives and drains your energy this week. Use the Energy audit to find the pattern.'),
    ('P2', 3, 'Run three tiny tests', 'Design a one hour test for three directions and try at least one of them.'),
    ('P2', 4, 'Choose two to test further', 'Pick the two directions that excite you most and write a next step for each.'),
    ('P3', 1, 'Pick a direction to plan around', 'Choose one direction to plan for, knowing you can change it later. Write why it fits you.'),
    ('P3', 2, 'Break it into steps', 'Turn the direction into small steps for the next year. Use the Ninety day step exercise.'),
    ('P3', 3, 'Find people and proof', 'List three people to talk to and one small project or class that shows your interest is real.'),
    ('P3', 4, 'Build your backup plan', 'Write a second path and the signs that would tell you to switch. Set your first date.'),
    ('P4', 1, 'Set your target', 'Name the roles or next steps you are aiming for and what a win looks like in six weeks.'),
    ('P4', 2, 'Update your materials', 'Refresh your resume and profile so they match your target. Ask one person to review them.'),
    ('P4', 3, 'Start outreach', 'Send your first messages to people in the field. Use the First message exercise.'),
    ('P4', 4, 'Practice interviews', 'Practice common questions out loud, using stories from classes, jobs, and projects.'),
    ('P4', 5, 'Apply and follow up', 'Send applications and follow up on earlier messages. Track everything in one list.'),
    ('P4', 6, 'Review and reset', 'Look at what worked, fix what did not, and plan your next six weeks.'),
    ('P5', 1, 'Review your current plan', 'Write your plan on one page. Mark what still excites you and what only feels like an obligation.'),
    ('P5', 2, 'Decide what to change', 'Keep, change, or drop each part, then choose one change to make in the next two weeks.');

-- Demo data refresh. INSERT OR IGNORE keeps old rows, so these keep an older
-- database in step with the current coach and client names.
UPDATE sessions SET coach = 'Lexy';
UPDATE bookings SET client = 'Joe Shmoe' WHERE booking_id = 'B101';
UPDATE bookings SET client = 'Jane Doe'  WHERE booking_id = 'B102';
UPDATE bookings SET client = 'Flo Snow'  WHERE booking_id = 'B103';
UPDATE bookings SET client = 'Moe Bro'   WHERE booking_id = 'B104';
UPDATE bookings SET client = 'Bo Crow'   WHERE booking_id = 'B105';
