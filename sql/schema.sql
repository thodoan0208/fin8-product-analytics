PRAGMA foreign_keys = ON;
CREATE TABLE courses(course_id INTEGER PRIMARY KEY, course_name TEXT NOT NULL);
CREATE TABLE lessons(lesson_id INTEGER PRIMARY KEY,course_id INTEGER NOT NULL REFERENCES courses(course_id),lesson_order INTEGER NOT NULL,lesson_name TEXT NOT NULL,UNIQUE(course_id,lesson_order));
CREATE TABLE dates(date TEXT PRIMARY KEY);
CREATE TABLE users(user_id INTEGER PRIMARY KEY,signup_date TEXT NOT NULL REFERENCES dates(date),channel TEXT NOT NULL,device TEXT NOT NULL,age_band TEXT NOT NULL,course_id INTEGER NOT NULL REFERENCES courses(course_id));
CREATE TABLE experiment_assignments(user_id INTEGER PRIMARY KEY REFERENCES users(user_id),experiment_id TEXT NOT NULL,variant TEXT NOT NULL CHECK(variant IN ('Control','Treatment')),assigned_date TEXT NOT NULL REFERENCES dates(date));
CREATE TABLE learning_events(event_id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(user_id),event_date TEXT NOT NULL REFERENCES dates(date),session_id TEXT NOT NULL,event_type TEXT NOT NULL CHECK(event_type IN ('session','lesson_started','lesson_completed')),lesson_id INTEGER REFERENCES lessons(lesson_id),CHECK((event_type='session' AND lesson_id IS NULL) OR (event_type<>'session' AND lesson_id IS NOT NULL)));
CREATE TABLE quiz_results(user_id INTEGER NOT NULL REFERENCES users(user_id),course_id INTEGER NOT NULL REFERENCES courses(course_id),phase TEXT NOT NULL CHECK(phase IN ('pre','post')),quiz_date TEXT NOT NULL REFERENCES dates(date),score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100),PRIMARY KEY(user_id,course_id,phase));
CREATE INDEX events_user_date ON learning_events(user_id,event_date);
