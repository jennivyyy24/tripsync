
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS trips (
    id SERIAL PRIMARY KEY,
    owner_id INTEGER NOT NULL REFERENCES users(id),
    title VARCHAR(200) NOT NULL,
    destination VARCHAR(200) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    invite_code VARCHAR(20) UNIQUE NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'KRW',
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    CHECK (end_date >= start_date)
);

CREATE TABLE IF NOT EXISTS trip_members (
    id SERIAL PRIMARY KEY,
    trip_id INTEGER NOT NULL
        REFERENCES trips(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL
        REFERENCES users(id) ON DELETE CASCADE,
    budget NUMERIC(12, 2) CHECK (budget >= 0),
    preferences JSONB DEFAULT '{}'::jsonb,
    joined_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (trip_id, user_id)
);

CREATE TABLE IF NOT EXISTS places (
    id SERIAL PRIMARY KEY,
    external_place_id VARCHAR(255),
    source VARCHAR(50) NOT NULL DEFAULT 'manual',
    name VARCHAR(255) NOT NULL,
    address TEXT,
    category VARCHAR(100),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    estimated_cost NUMERIC(12, 2)
        CHECK (estimated_cost >= 0),
    currency VARCHAR(3),
    cost_source TEXT,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (source, external_place_id)
);

CREATE TABLE IF NOT EXISTS proposals (
    id SERIAL PRIMARY KEY,
    trip_id INTEGER NOT NULL
        REFERENCES trips(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL,
    place_id INTEGER REFERENCES places(id),
    description TEXT,
    ai_analysis JSONB,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    estimated_cost NUMERIC(12, 2) CHECK (estimated_cost >= 0),
    currency VARCHAR(3),
    cost_source TEXT,
    FOREIGN KEY (trip_id, user_id)
        REFERENCES trip_members(trip_id, user_id)
        ON DELETE CASCADE,
    UNIQUE (id, trip_id)
);

CREATE TABLE IF NOT EXISTS votes (
    id SERIAL PRIMARY KEY,
    proposal_id INTEGER NOT NULL,
    trip_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    vote_type VARCHAR(20) NOT NULL
        CHECK (vote_type IN ('like', 'dislike', 'must_visit')),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (proposal_id, trip_id)
        REFERENCES proposals(id, trip_id)
        ON DELETE CASCADE,
    FOREIGN KEY (trip_id, user_id)
        REFERENCES trip_members(trip_id, user_id)
        ON DELETE CASCADE,
    UNIQUE (proposal_id, user_id)
);

CREATE TABLE IF NOT EXISTS itineraries (
    id SERIAL PRIMARY KEY,

    trip_id INTEGER NOT NULL
        REFERENCES trips(id) ON DELETE CASCADE,

    title VARCHAR(200) NOT NULL,

    explanation TEXT,

    strategy VARCHAR(30)
        CHECK (
            strategy IN (
                'balanced',
                'budget_focused',
                'must_visit_focused'
            )
        ),

    generation_id UUID,

    total_cost NUMERIC(12, 2)
        CHECK (total_cost >= 0),

    evaluation JSONB,

    validation JSONB,

    compromise JSONB,

    trip_snapshot JSONB,

    revision_count INTEGER DEFAULT 0
        CHECK (revision_count BETWEEN 0 AND 2),

    generation_status VARCHAR(20)
        CHECK (
            generation_status IN (
                'success',
                'partial_success'
            )
        ),

    status VARCHAR(20) DEFAULT 'candidate'
        CHECK (
            status IN (
                'candidate',
                'selected',
                'rejected'
            )
        ),

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX IF NOT EXISTS one_selected_itinerary
ON itineraries(trip_id)
WHERE status = 'selected';

CREATE TABLE IF NOT EXISTS itinerary_items (
    id SERIAL PRIMARY KEY,

    itinerary_id INTEGER NOT NULL
        REFERENCES itineraries(id) ON DELETE CASCADE,

    place_id INTEGER NOT NULL
        REFERENCES places(id),

    proposal_id INTEGER,

    day_number INTEGER NOT NULL
        CHECK (day_number > 0),

    visit_order INTEGER NOT NULL
        CHECK (visit_order > 0),

    start_time TIME,

    end_time TIME,

    estimated_cost NUMERIC(12, 2)
        CHECK (estimated_cost >= 0),

    notes TEXT,

    place_snapshot JSONB,

    UNIQUE (
        itinerary_id,
        day_number,
        visit_order
    )
);

CREATE INDEX IF NOT EXISTS idx_itineraries_trip_status
ON itineraries(trip_id, status);


CREATE INDEX IF NOT EXISTS idx_itineraries_generation
ON itineraries(trip_id, generation_id);


CREATE UNIQUE INDEX IF NOT EXISTS unique_generation_strategy
ON itineraries(trip_id, generation_id, strategy);