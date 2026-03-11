CREATE TABLE IF NOT EXISTS refuges (
    id TEXT PRIMARY KEY,              -- identifiant unique du refuge
    name TEXT,
    telephone TEXT,
    email TEXT,
    website TEXT,
    address TEXT,
    postal_code TEXT,
    city TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    jsonld JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
