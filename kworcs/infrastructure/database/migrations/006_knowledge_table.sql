CREATE TABLE IF NOT EXISTS knowledgebase_folders (
    id INTEGER PRIMARY KEY,
    name TEXT,
    parent_id INTEGER,
    projection_id INTEGER,
    created_at_ms INTEGER,
    last_opened_at_ms INTEGER,
    is_collapsed INTEGER NOT NULL DEFAULT 0,
    selected_document_id INTEGER
);

ALTER TABLE tasks
ADD COLUMN selected_document_id INTEGER;

INSERT OR IGNORE INTO app_state (key, value) VALUES
    ('selected_knowledgebase_folder_id', ''),
    ('previously_selected_knowledgebase_folder_id', '');

CREATE TABLE IF NOT EXISTS Documents (
    id INTEGER PRIMARY KEY,
    filename TEXT,
    document_type TEXT,
    document_format TEXT,
    created_at_ms INTEGER,
    last_opened_at_ms INTEGER,
    auto_launch INTEGER
);

CREATE TABLE IF NOT EXISTS TaskDocumentReference (
	id INTEGER PRIMARY KEY,
    task_id INTEGER,
    document_id INTEGER REFERENCES KnowledgebaseDocumentOwnership(id)
);

CREATE TABLE TaskDocumentOwnership (
    document_id INTEGER PRIMARY KEY
        REFERENCES Document(id),
    task_id INTEGER NOT NULL
        REFERENCES Task(id)
);

CREATE TABLE KnowledgebaseDocumentOwnership (
    document_id INTEGER PRIMARY KEY
        REFERENCES Document(id),
    knowledgebase_folder_id INTEGER NOT NULL
        REFERENCES KnowledgebaseFolder(id)
);

INSERT OR IGNORE INTO app_state (key, value) VALUES
    ('show_completed_tasks', '1');