-- Database schema. Applied automatically at every start (safe to run repeatedly).

CREATE TABLE IF NOT EXISTS files (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    path          TEXT    NOT NULL UNIQUE,
    sha256        TEXT    NOT NULL,
    size          INTEGER NOT NULL,
    registered_at TEXT    NOT NULL,
    last_checked  TEXT,
    last_status   TEXT    NOT NULL DEFAULT 'REGISTERED',
    record_mac    TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS versions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    path       TEXT    NOT NULL,
    version    INTEGER NOT NULL,
    sha256     TEXT    NOT NULL,
    size       INTEGER NOT NULL,
    note       TEXT    NOT NULL DEFAULT '',
    created_at TEXT    NOT NULL,
    content    BLOB    NOT NULL,
    UNIQUE (path, version)
);

CREATE TABLE IF NOT EXISTS audit_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    event      TEXT NOT NULL,
    status     TEXT NOT NULL,
    file_path  TEXT NOT NULL DEFAULT '',
    details    TEXT NOT NULL DEFAULT '',
    prev_hash  TEXT NOT NULL,
    entry_hash TEXT NOT NULL
);
