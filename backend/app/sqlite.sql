CREATE TABLE IF NOT EXISTS cars (
    car_id INTEGER NOT NULL,
    brand_name VARCHAR,
    model_name VARCHAR,
    production_year INTEGER,
    base_type VARCHAR,
    status VARCHAR,
    base_color VARCHAR,
    mileage INTEGER,
    fuel_type VARCHAR,
    transmission VARCHAR,
    drivetrain VARCHAR,
    engine_volume FLOAT,
    number_of_gears INTEGER,
    PRIMARY KEY (car_id)
);

CREATE TABLE IF NOT EXISTS currency_rate (
    currency_rate_id INTEGER NOT NULL,
    updated_at DATETIME,
    cof_usd NUMERIC,
    cof_azn NUMERIC,
    cof_gbp NUMERIC,
    cof_pln NUMERIC,
    PRIMARY KEY (currency_rate_id)
);

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER NOT NULL,
    name VARCHAR,
    email VARCHAR,
    password_hash VARCHAR,
    is_active BOOLEAN,
    PRIMARY KEY (user_id),
    UNIQUE (email)
);

CREATE TABLE IF NOT EXISTS car_specs (
    car_specs_id INTEGER NOT NULL,
    car_id INTEGER,
    abs BOOLEAN,
    tcs BOOLEAN,
    airbag BOOLEAN,
    park_sensors BOOLEAN,
    rear_camera BOOLEAN,
    alarm BOOLEAN,
    ac BOOLEAN,
    cruise_control BOOLEAN,
    climate_control BOOLEAN,
    heated_seats BOOLEAN,
    leather_seats BOOLEAN,
    xenon_lights BOOLEAN,
    intelligent_lights BOOLEAN,
    multimedia BOOLEAN,
    car_play BOOLEAN,
    alloy_wheels BOOLEAN,
    sunroof BOOLEAN,
    air_suspension BOOLEAN,
    navigation BOOLEAN,
    adaptive_cruise BOOLEAN,
    keyless BOOLEAN,
    service_book BOOLEAN,
    tow_bar BOOLEAN,
    led_lights BOOLEAN,
    PRIMARY KEY (car_specs_id),
    UNIQUE (car_id),
    FOREIGN KEY(car_id) REFERENCES cars (car_id)
);

CREATE TABLE IF NOT EXISTS listings (
    listing_id INTEGER NOT NULL,
    car_id INTEGER,
    user_id INTEGER,
    city VARCHAR,
    phone VARCHAR,
    description VARCHAR,
    listing_price_eur NUMERIC(12, 2),
    predicted_price_eur NUMERIC(12, 2),
    predicted_at DATETIME,
    listing_status VARCHAR,
    views_count INTEGER,
    PRIMARY KEY (listing_id),
    FOREIGN KEY(car_id) REFERENCES cars (car_id),
    FOREIGN KEY(user_id) REFERENCES users (user_id)
);

CREATE TABLE IF NOT EXISTS user_sessions (
    session_id INTEGER NOT NULL,
    user_id INTEGER,
    token_hash VARCHAR,
    expires_at DATETIME,
    revoked_at DATETIME,
    PRIMARY KEY (session_id),
    FOREIGN KEY(user_id) REFERENCES users (user_id),
    UNIQUE (token_hash)
);

CREATE TABLE IF NOT EXISTS favorites (
    user_id INTEGER NOT NULL,
    listing_id INTEGER NOT NULL,
    PRIMARY KEY (user_id, listing_id),
    FOREIGN KEY(user_id) REFERENCES users (user_id),
    FOREIGN KEY(listing_id) REFERENCES listings (listing_id)
);

CREATE TABLE IF NOT EXISTS listing_images (
    image_id INTEGER NOT NULL,
    listing_id INTEGER,
    storage_path VARCHAR,
    thumbnail_path VARCHAR,
    position INTEGER,
    is_main BOOLEAN,
    PRIMARY KEY (image_id),
    FOREIGN KEY(listing_id) REFERENCES listings (listing_id)
);
