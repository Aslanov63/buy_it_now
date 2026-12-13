# Explicit projection keeps private user and contact fields out of public responses.
PUBLIC_FIELDS = """
listing_id,user_id,listing_price_eur,predicted_price_eur,listing_status,
city,description,views_count,users!listings_user_id_fkey!inner(name),
cars!listings_car_id_fkey!inner(brand_name,model_name,production_year,base_type,status,base_color,
mileage,fuel_type,transmission,drivetrain,engine_volume,number_of_gears,car_specs!car_specs_car_id_fkey(*)),
listing_images!listing_images_listing_id_fkey(position,is_main,storage_path,thumbnail_path)
"""
OWNER_FIELDS = "listing_id,car_id,user_id,listing_status,listing_images!listing_images_listing_id_fkey(storage_path,thumbnail_path,position,is_main)"
