from pathlib import Path
from db import get_db_connection

schema_path = Path(__file__).parent / "schema.sql"

with get_db_connection() as conn:
    with conn.cursor() as cur:
        cur.execute(schema_path.read_text(encoding="utf-8"))

    conn.commit()

print("Database tables created successfully!")