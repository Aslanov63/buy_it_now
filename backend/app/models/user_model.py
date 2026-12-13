GET_USER = """SELECT user_id, name, password_hash, is_active FROM users
WHERE lower(trim(email)) = ?"""
CREATE_USER = """INSERT INTO users (name, email, password_hash, is_active)
VALUES (?, ?, ?, TRUE) ON CONFLICT DO NOTHING RETURNING user_id, name"""
CREATE_SESSION = """INSERT INTO user_sessions (user_id, token_hash, expires_at)
VALUES (?, ?, ?)"""
GET_SESSION = """SELECT u.user_id, u.email, u.name, s.session_id
FROM user_sessions s JOIN users u ON u.user_id = s.user_id
WHERE s.token_hash = ? AND s.revoked_at IS NULL AND s.expires_at > ? AND u.is_active"""
