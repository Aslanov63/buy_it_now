# Explicit projection keeps private user and contact fields out of public responses.
PUBLIC_FIELDS = """
listing_id,user_id,listing_price_eur,predicted_price_eur,listing_status,
city,description,views_count,users!inner(name),
cars!inner(brand_name,model_name,production_year,base_type,status,base_color,
mileage,fuel_type,transmission,drivetrain,engine_volume,number_of_gears,car_specs(*)),
listing_images(position,is_main,storage_path,thumbnail_path)
"""
OWNER_FIELDS = "listing_id,car_id,user_id,listing_status,listing_images(storage_path,thumbnail_path,position,is_main)"
