-- ==========================================================
-- VisionGuard AI — Supabase / PostgreSQL Database Schema
-- Run this script in the Supabase Dashboard -> SQL Editor
-- ==========================================================

-- 1. Enable UUID Extension (standard in PostgreSQL / Supabase)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 2. Drop existing tables if re-initializing (Optional, commented out by default)
-- DROP TABLE IF EXISTS detected_issues CASCADE;
-- DROP TABLE IF EXISTS analyses CASCADE;

-- 3. Create 'analyses' Table
CREATE TABLE IF NOT EXISTS analyses (
    id VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    original_filename VARCHAR(255) NOT NULL,
    stored_filename VARCHAR(255) NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    file_size INTEGER NOT NULL CHECK (file_size >= 0),
    image_width INTEGER NOT NULL CHECK (image_width > 0),
    image_height INTEGER NOT NULL CHECK (image_height > 0),
    
    -- Quality Evaluation Metrics
    quality_score DOUBLE PRECISION NOT NULL CHECK (quality_score >= 0.0 AND quality_score <= 100.0),
    quality_label VARCHAR(50) NOT NULL,
    overall_confidence DOUBLE PRECISION NOT NULL CHECK (overall_confidence >= 0.0 AND overall_confidence <= 1.0),
    
    -- Processing Metadata, Explainability & Spatial Heatmap
    processing_time_ms DOUBLE PRECISION NOT NULL CHECK (processing_time_ms >= 0.0),
    model_version VARCHAR(50) NOT NULL DEFAULT 'v1.0.0',
    image_statistics JSONB DEFAULT '{}'::JSONB,
    explanation JSONB DEFAULT '{}'::JSONB,
    heatmap_data JSONB DEFAULT '{}'::JSONB,
    
    -- Timestamp
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. Create 'detected_issues' Table
CREATE TABLE IF NOT EXISTS detected_issues (
    id VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    analysis_id VARCHAR(36) NOT NULL REFERENCES analyses(id) ON DELETE CASCADE,
    issue_type VARCHAR(100) NOT NULL,
    severity VARCHAR(50) NOT NULL,
    confidence DOUBLE PRECISION NOT NULL CHECK (confidence >= 0.0 AND confidence <= 1.0),
    score_or_measurement DOUBLE PRECISION NOT NULL,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 5. Performance Indexes
CREATE INDEX IF NOT EXISTS ix_analyses_created_at_desc ON analyses (created_at DESC);
CREATE INDEX IF NOT EXISTS ix_analyses_quality_label ON analyses (quality_label);
CREATE INDEX IF NOT EXISTS ix_analyses_original_filename ON analyses (original_filename);

CREATE INDEX IF NOT EXISTS ix_detected_issues_analysis_id ON detected_issues (analysis_id);
CREATE INDEX IF NOT EXISTS ix_detected_issues_issue_type ON detected_issues (issue_type);

-- 6. Row Level Security (RLS) - Recommended for Supabase
-- Enable RLS
ALTER TABLE analyses ENABLE ROW LEVEL SECURITY;
ALTER TABLE detected_issues ENABLE ROW LEVEL SECURITY;

-- Allow all operations for authenticated and anonymous API access (FastAPI Backend / Supabase Client)
DROP POLICY IF EXISTS "Allow full access to analyses" ON analyses;
CREATE POLICY "Allow full access to analyses"
    ON analyses
    FOR ALL
    TO public
    USING (true)
    WITH CHECK (true);

DROP POLICY IF EXISTS "Allow full access to detected_issues" ON detected_issues;
CREATE POLICY "Allow full access to detected_issues"
    ON detected_issues
    FOR ALL
    TO public
    USING (true)
    WITH CHECK (true);

-- ==========================================================
-- Schema creation complete!
-- ==========================================================
