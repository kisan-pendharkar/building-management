-- =============================================================================
-- Building Management System – PostgreSQL Initialization Script
-- This script runs once when the Postgres container is first created.
-- =============================================================================

-- ---------------------------------------------------------------------------
-- Timezone
-- ---------------------------------------------------------------------------
SET timezone = 'UTC';

-- ---------------------------------------------------------------------------
-- Extensions
-- ---------------------------------------------------------------------------

-- UUID generation functions (uuid_generate_v4(), etc.)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Trigram-based fuzzy text search (used for member/flat search)
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Cryptographic functions (pgcrypto) – useful for token generation
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Case-insensitive text type
CREATE EXTENSION IF NOT EXISTS "citext";

-- ---------------------------------------------------------------------------
-- Default search path
-- ---------------------------------------------------------------------------
ALTER DATABASE building_management SET search_path TO public;

-- ---------------------------------------------------------------------------
-- Grant privileges to the application user
-- ---------------------------------------------------------------------------
GRANT ALL PRIVILEGES ON DATABASE building_management TO bms_user;
GRANT ALL PRIVILEGES ON SCHEMA public TO bms_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO bms_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO bms_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON FUNCTIONS TO bms_user;

-- ---------------------------------------------------------------------------
-- GIN indexes for JSONB columns (created here so Alembic doesn't need to
-- know about them, and they're available from the very first migration)
-- ---------------------------------------------------------------------------
-- These are advisory – Alembic will create the tables; these indexes run
-- after the tables exist (triggered by init.sql on first start only).
-- If the tables don't exist yet, Postgres will silently skip via DO blocks.

DO $$
BEGIN
    -- Index for amenities JSONB on buildings table
    IF EXISTS (
        SELECT 1 FROM information_schema.tables
        WHERE table_schema = 'public' AND table_name = 'buildings'
    ) THEN
        CREATE INDEX IF NOT EXISTS idx_buildings_amenities_gin
            ON buildings USING GIN (amenities);
    END IF;

    -- Trigram index for fast member name search
    IF EXISTS (
        SELECT 1 FROM information_schema.tables
        WHERE table_schema = 'public' AND table_name = 'members'
    ) THEN
        CREATE INDEX IF NOT EXISTS idx_members_first_name_trgm
            ON members USING GIN (first_name gin_trgm_ops);
        CREATE INDEX IF NOT EXISTS idx_members_last_name_trgm
            ON members USING GIN (last_name gin_trgm_ops);
    END IF;
END
$$;
