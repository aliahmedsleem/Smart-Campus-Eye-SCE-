# Local database and authentication

Install requirements, run python scripts/create_admin.py, then start uvicorn on 127.0.0.1. Use /api/docs to test login and protected student APIs. SQLite is the local default; PostgreSQL requires a driver and SCE_DATABASE_URL. Schema creation is initial only, not a migration system. Passwords use Argon2id; opaque bearer tokens are stored as SHA-256 digests and expire after eight hours. Logout revokes the token. Admin can create/update student records; authenticated security users can read them. No biometric records are stored.

Development only: frontend login and directory are not connected yet. Dashboard remains an empty-state placeholder. Production requires TLS, login rate limiting, audit logs, migration tooling, backup, retention controls, and authorization review. Do not expose this service publicly yet.
