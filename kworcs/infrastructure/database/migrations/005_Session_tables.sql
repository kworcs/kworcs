CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY,
    started_at_ms INTEGER NOT NULL,
    ended_at_ms INTEGER,
    last_pulse_ms INTEGER,
    timezone_id INTEGER REFERENCES timezones(id)
);

CREATE TABLE IF NOT EXISTS absences (
    id INTEGER PRIMARY KEY,
    session_id INTEGER,
    started_at_ms INTEGER NOT NULL,
    ended_at_ms INTEGER,
    last_pulse_ms INTEGER,
    timezone_id INTEGER REFERENCES timezones(id),

    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

CREATE INDEX IF NOT EXISTS idx_absence_session_id
ON absences(session_id);

CREATE TABLE IF NOT EXISTS db_sessions (
    id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL,
    started_at_ms INTEGER NOT NULL,
    ended_at_ms INTEGER NOT NULL,
    timezone_id INTEGER REFERENCES timezones(id),

    day_id INTEGER,
    week_id INTEGER,
    month_id INTEGER,
    quarter_id INTEGER,
    year_id INTEGER,

    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

CREATE TABLE IF NOT EXISTS db_absences (
    id INTEGER PRIMARY KEY,
    db_session_id INTEGER NOT NULL,
    session_id INTEGER NOT NULL,
    orig_absence_id INTEGER NOT NULL,
    started_at_ms INTEGER NOT NULL,
    ended_at_ms INTEGER NOT NULL,
    timezone_id INTEGER REFERENCES timezones(id),

    day_id INTEGER,
    week_id INTEGER,
    month_id INTEGER,
    quarter_id INTEGER,
    year_id INTEGER,

    FOREIGN KEY (db_session_id) REFERENCES db_sessions(id),
    FOREIGN KEY (orig_absence_id) REFERENCES absences(id)
);

CREATE INDEX IF NOT EXISTS idx_db_absence_session_id
ON db_absences(db_session_id);

-- Rename old table
ALTER TABLE timeboxes RENAME TO timeboxes_old;


CREATE TABLE IF NOT EXISTS timezones (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

-- Recreate with nullable task_id
CREATE TABLE timeboxes (
    id INTEGER PRIMARY KEY,
    task_id INTEGER,
    started_at_ms INTEGER NOT NULL,
    ended_at_ms INTEGER,
    timezone_id INTEGER REFERENCES timezones(id),
    last_pulse_ms INTEGER,
    marked_for_deletion INTEGER NOT NULL DEFAULT 0
);

-- Copy data
INSERT INTO timeboxes (
    id,
    task_id,
    started_at_ms,
    ended_at_ms,
    last_pulse_ms,
    marked_for_deletion
)
SELECT
    id,
    task_id,
    started_at_ms,
    ended_at_ms,
    last_pulse_ms,
    marked_for_deletion
FROM timeboxes_old;

-- Remove old table
DROP TABLE timeboxes_old;


CREATE INDEX IF NOT EXISTS idx_timeboxes_started_at
ON timeboxes(started_at_ms);


INSERT OR IGNORE INTO app_state (key, value) VALUES
    ('checkpoint_temporal_normalisation_session_processed', '0');




ALTER TABLE time_entries
ADD COLUMN timezone_id INTEGER REFERENCES timezones(id);

ALTER TABLE day_bounded_time_entries
ADD COLUMN timezone_id INTEGER REFERENCES timezones(id);

ALTER TABLE day_bounded_timeboxes
ADD COLUMN timezone_id INTEGER REFERENCES timezones(id);
