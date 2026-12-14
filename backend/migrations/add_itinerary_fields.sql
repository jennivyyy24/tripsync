ALTER TABLE itineraries

    ADD COLUMN IF NOT EXISTS strategy VARCHAR(30)
        CHECK (
            strategy IN (
                'balanced',
                'budget_focused',
                'must_visit_focused'
            )
        ),

    ADD COLUMN IF NOT EXISTS generation_id UUID,

    ADD COLUMN IF NOT EXISTS validation JSONB,

    ADD COLUMN IF NOT EXISTS compromise JSONB,

    ADD COLUMN IF NOT EXISTS revision_count INTEGER
        DEFAULT 0
        CHECK (revision_count BETWEEN 0 AND 2),

    ADD COLUMN IF NOT EXISTS generation_status VARCHAR(20)
        CHECK (
            generation_status IN (
                'success',
                'partial_success'
            )
        ),

    ADD COLUMN IF NOT EXISTS trip_snapshot JSONB;


ALTER TABLE itinerary_items

    ADD COLUMN IF NOT EXISTS proposal_id INTEGER,

    ADD COLUMN IF NOT EXISTS place_snapshot JSONB;


CREATE INDEX IF NOT EXISTS idx_itineraries_trip_status
ON itineraries(trip_id, status);


CREATE INDEX IF NOT EXISTS idx_itineraries_generation
ON itineraries(trip_id, generation_id);


CREATE UNIQUE INDEX IF NOT EXISTS unique_generation_strategy
ON itineraries(trip_id, generation_id, strategy);