USER_FIELDS = "user_id,name,password_hash,is_active"
SESSION_FIELDS = "session_id,user_id,users!inner(name,email,is_active)"
