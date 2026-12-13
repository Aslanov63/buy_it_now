SELECT_LISTINGS = """
SELECT l.listing_id, l.listing_price_eur, l.predicted_price_eur,
       l.listing_status, l.city, l.description, l.views_count, l.user_id,
       u.name AS seller, c.brand_name, c.model_name, c.production_year,
       c.base_type, c.status, c.base_color, c.mileage, c.fuel_type,
       c.transmission, c.drivetrain, c.engine_volume, c.number_of_gears,
       {equipment}, i.storage_path, i.thumbnail_path {private}
FROM listings l
JOIN users u ON u.user_id = l.user_id
JOIN cars c ON c.car_id = l.car_id
LEFT JOIN car_specs f ON f.car_id = c.car_id
LEFT JOIN listing_images i ON i.listing_id = l.listing_id
WHERE {condition}
ORDER BY l.listing_id DESC, i.is_main DESC, i.position
"""
CREATE = """INSERT INTO listings
(car_id,city,listing_price_eur,phone,description,predicted_price_eur,predicted_at,user_id,listing_status,views_count)
VALUES (?,?,?,?,?,?,?,?,'active',0) RETURNING listing_id"""
UPDATE = """UPDATE listings SET car_id=?, city=?, listing_price_eur=?, phone=?,
description=?, predicted_price_eur=?, predicted_at=? WHERE user_id=? AND listing_id=?"""
ADD_IMAGE = """INSERT INTO listing_images
(listing_id,position,is_main,storage_path,thumbnail_path) VALUES (?,?,?,?,?)"""
