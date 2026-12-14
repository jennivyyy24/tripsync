from pathlib import Path

from db import get_db_connection


BASE_PATH = Path(__file__).parent

migration_path = (
    BASE_PATH
    / "migrations"
    / "add_itinerary_fields.sql"
)


def main():

    sql = migration_path.read_text(
        encoding="utf-8"
    )

    with get_db_connection() as conn:

        with conn.cursor() as cur:

            cur.execute(sql)

        conn.commit()

    print("Itinerary migration completed successfully!")


if __name__ == "__main__":

    main()