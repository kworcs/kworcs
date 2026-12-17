-- VelocityTools Database Schema
-- Initial schema for the first public release.

-- ============================================================================
-- Schema Migrations
-- ============================================================================

CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at DATETIME NOT NULL
);

-- ============================================================================
-- Tasks
-- ============================================================================

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    name TEXT,
    parent_id INTEGER,
    projection_id INTEGER,
    created_at_ms INTEGER,
    completed_at_ms INTEGER,
    enable_absence_detection INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS projections (
    id INTEGER PRIMARY KEY,
    name TEXT,
    parent_id INTEGER,
    is_pinned INTEGER DEFAULT 0,
    selected_task_id INTEGER,
    previously_selected_task_id INTEGER
);

-- ============================================================================
-- Time Entries
-- ============================================================================

CREATE TABLE IF NOT EXISTS time_entries (
    id INTEGER PRIMARY KEY,
    task_id INTEGER,
    started_at_ms INTEGER,
    ended_at_ms INTEGER,
    duration_seconds INTEGER,
    timebox_id INTEGER,
    last_pulse_ms INTEGER,
    marked_for_deletion INTEGER NOT NULL DEFAULT 0
);

-- ============================================================================
-- Timeboxes
-- ============================================================================

CREATE TABLE IF NOT EXISTS timeboxes (
    id INTEGER PRIMARY KEY,
    task_id INTEGER NOT NULL,
    started_at_ms INTEGER NOT NULL,
    ended_at_ms INTEGER,
    time_zone TEXT,
    last_pulse_ms INTEGER,
    marked_for_deletion INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_timeboxes_started_at
ON timeboxes(started_at_ms);

-- ============================================================================
-- Application State
-- ============================================================================

CREATE TABLE IF NOT EXISTS app_state (
    key TEXT PRIMARY KEY,
    value TEXT
);

INSERT OR IGNORE INTO app_state (key, value) VALUES
    ('window_size_width', '1397'),
    ('window_size_height', '775'),
    ('window_x_pos', '123'),
    ('window_y_pos', '123'),

    ('selected_task_id', ''),
    ('previously_selected_task_id', ''),
    ('selected_projection_id', ''),

    ('obsidian_service_active', '1'),
    ('system_notification_service_active', '1'),
    ('absence_detection_service_active', '1'),

    ('checkpoint_temporal_normalisation_processed', '0'),

    ('current_day_id', '0'),
    ('current_week_id', '0'),
    ('current_month_id', '0'),
    ('current_quarter_id', '0'),
    ('current_year_id', '0'),
    ('admin_tab_visible', '0'),
	('ui_theme', 'nord-light');

-- ============================================================================
-- Periods
-- ============================================================================

CREATE TABLE IF NOT EXISTS periods (
    id INTEGER PRIMARY KEY,
    period_type TEXT,
    year INTEGER,
    month INTEGER,
    day INTEGER,
    week INTEGER,
    weekday_int INTEGER,
    quarter INTEGER,
    is_week_start INTEGER,
    is_month_start INTEGER,
    is_quarter_start INTEGER,
    is_year_start INTEGER,
    year_id INTEGER,
    quarter_id INTEGER,
    month_id INTEGER,
    week_id INTEGER
);

-- ============================================================================
-- Day-Bounded Time Entries
-- ============================================================================

CREATE TABLE IF NOT EXISTS day_bounded_time_entries (
    id INTEGER PRIMARY KEY,
    started_at_ms INTEGER,
    ended_at_ms INTEGER,
    duration_ms INTEGER,
    absence_ms INTEGER DEFAULT 0,
    task_id INTEGER,
    timebox_id INTEGER,
    orig_timebox_id INTEGER,
    orig_time_entry_id INTEGER
);

-- started_at DATETIME,
-- ended_at DATETIME,


-- ============================================================================
-- Day-Bounded Timeboxes
-- ============================================================================

CREATE TABLE IF NOT EXISTS day_bounded_timeboxes (
    id INTEGER PRIMARY KEY,
    started_at_ms INTEGER,
    ended_at_ms INTEGER,
    duration_ms INTEGER,
    absence_ms INTEGER,
    task_id INTEGER NOT NULL,
    orig_timebox_id INTEGER,
    day_id INTEGER,
    week_id INTEGER,
    month_id INTEGER,
    quarter_id INTEGER,
    year_id INTEGER
);

-- started_at DATETIME,
-- ended_at DATETIME,


-- ============================================================================
-- Task Duration Metrics
-- ============================================================================

CREATE TABLE IF NOT EXISTS task_duration_metrics (
    id INTEGER PRIMARY KEY,
    task_id INTEGER NOT NULL,
    period_type TEXT NOT NULL,
    period_id INTEGER,
    duration_ms INTEGER,
    absence_ms INTEGER,
    current_duration_ms INTEGER,
    current_absence_ms INTEGER
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_tdm_unique_period
ON task_duration_metrics (
    task_id,
    period_type,
    period_id
);
