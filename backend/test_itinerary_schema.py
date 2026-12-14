from db import get_db_connection


EXPECTED_COLUMNS = {
    "itineraries": {
        "strategy",
        "generation_id",
        "validation",
        "compromise",
        "revision_count",
        "generation_status",
        "trip_snapshot"
    },
    "itinerary_items": {
        "proposal_id",
        "place_snapshot"
    }
}


EXPECTED_INDEXES = {
    "one_selected_itinerary",
    "idx_itineraries_trip_status",
    "idx_itineraries_generation",
    "unique_generation_strategy"
}


def main():

    print("=== Itinerary Schema Tests ===")

    with get_db_connection() as conn:

        with conn.cursor() as cur:

            for table, expected in EXPECTED_COLUMNS.items():

                cur.execute("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                    AND table_name = %s
                """, (table,))

                actual = {
                    row["column_name"]
                    for row in cur.fetchall()
                }

                missing = expected - actual

                assert not missing, (
                    f"{table}: Missing columns {missing}"
                )

                print(f"[PASS] {table} columns")


            cur.execute("""
                SELECT indexname
                FROM pg_indexes
                WHERE schemaname = 'public'
                AND tablename = 'itineraries'
            """)

            actual_indexes = {
                row["indexname"]
                for row in cur.fetchall()
            }

            missing_indexes = (
                EXPECTED_INDEXES - actual_indexes
            )

            assert not missing_indexes, (
                f"Missing indexes: {missing_indexes}"
            )

            print("[PASS] Itinerary indexes")


            cur.execute("""
                SELECT COUNT(*) AS count
                FROM trips
                WHERE id = 2
            """)

            assert cur.fetchone()["count"] == 1

            print("[PASS] Existing test trip preserved")


    print("\nALL 4 SCHEMA TESTS PASSED!")


if __name__ == "__main__":

    main()