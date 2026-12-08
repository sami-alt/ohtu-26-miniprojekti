CREATE TABLE reference_entries (
  reference_type TEXT NOT NULL,
  citation_key TEXT PRIMARY KEY NOT NULL
);

CREATE TABLE reference_fields (
  reference_key TEXT REFERENCES reference_entries(citation_key) ON DELETE CASCADE ON UPDATE CASCADE,
  name TEXT NOT NULL,
  value TEXT,

  UNIQUE (reference_key, name)
);

CREATE TABLE tag_entries (
  reference_key TEXT REFERENCES reference_entries(citation_key) ON DELETE CASCADE ON UPDATE CASCADE,
  tag_name TEXT NOT NULL,

  UNIQUE (reference_key, tag_name)
);