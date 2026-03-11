-- ============================================================
--  SCHEMA SQL POUR pet-scraper
--  Structure propre, évolutive, optimisée pour le dashboard
-- ============================================================

CREATE TABLE IF NOT EXISTS animals (
    id BIGINT PRIMARY KEY,

    -- Informations générales
    name TEXT,
    species TEXT,
    race TEXT,
    description TEXT,

    -- Images
    image_url TEXT,
    r2_url TEXT,

    -- Âge (calculé depuis le JSON via age_parser.py)
    birth_date DATE,
    age_years INT,
    age_months INT,
    age_text TEXT,

    -- Refuge
    refuge_id TEXT,
    refuge_jsonld JSONB,
    refuge_localisation JSONB,

    -- Données brutes
    caracteristiques JSONB,
    conditions_adoption JSONB,

    -- Source
    source_url TEXT,

    -- Métadonnées
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);

-- ============================================================
-- INDEXES POUR PERFORMANCE
-- ============================================================

-- Recherche par espèce (chiens, chats…)
CREATE INDEX IF NOT EXISTS idx_animals_species
    ON animals(species);

-- Tri et filtres par âge
CREATE INDEX IF NOT EXISTS idx_animals_birth_date
    ON animals(birth_date);

-- Filtrage des animaux actifs / supprimés
CREATE INDEX IF NOT EXISTS idx_animals_is_active
    ON animals(is_active);

-- Recherche par refuge
CREATE INDEX IF NOT EXISTS idx_animals_refuge_id
    ON animals(refuge_id);

-- Recherche par nom
CREATE INDEX IF NOT EXISTS idx_animals_name
    ON animals(name);

-- Recherche par race
CREATE INDEX IF NOT EXISTS idx_animals_race
    ON animals(race);

-- ============================================================
-- TRIGGER POUR METTRE À JOUR updated_at AUTOMATIQUEMENT
-- ============================================================

CREATE OR REPLACE FUNCTION update_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_update_timestamp ON animals;

CREATE TRIGGER trg_update_timestamp
BEFORE UPDATE ON animals
FOR EACH ROW
EXECUTE FUNCTION update_timestamp();
