-- status: pending (waiting for review), approved (public), denied, hidden (owner's own, not public)
CREATE TABLE notes(
  id TEXT PRIMARY KEY, num INTEGER NOT NULL UNIQUE, status TEXT NOT NULL, visitor INTEGER NOT NULL DEFAULT 0, name TEXT NOT NULL DEFAULT '',
  data TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0, reply TEXT NOT NULL DEFAULT '', made TEXT NOT NULL, edited TEXT NOT NULL, keyhash TEXT UNIQUE);
CREATE INDEX notes_status ON notes(status);
CREATE TABLE pics(id TEXT PRIMARY KEY, body BLOB NOT NULL, made TEXT NOT NULL);
CREATE TABLE meta(k TEXT PRIMARY KEY, v INTEGER NOT NULL);
INSERT INTO meta VALUES('rev',1);
-- last number given out, so a number is never used twice, even after a delete
INSERT INTO meta VALUES('num',0);
-- how often one connection did something in one hour; k holds a scrambled address, never the address itself
CREATE TABLE hits(k TEXT PRIMARY KEY, hour INTEGER NOT NULL, n INTEGER NOT NULL);
