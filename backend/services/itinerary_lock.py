from contextlib import contextmanager

from db import get_db_connection


LOCK_NAMESPACE = 1403


class GenerationInProgressError(Exception):

    pass


@contextmanager
def acquire_generation_lock(trip_id):

    with get_db_connection() as conn:

        conn.autocommit = True

        with conn.cursor() as cur:

            cur.execute("""
                SELECT pg_try_advisory_lock(
                    %s, %s
                ) AS acquired
            """, (
                LOCK_NAMESPACE,
                trip_id
            ))

            acquired = cur.fetchone()["acquired"]

            if not acquired:

                raise GenerationInProgressError(
                    "Generation already in progress"
                )

            try:

                yield

            finally:

                cur.execute("""
                    SELECT pg_advisory_unlock(
                        %s, %s
                    )
                """, (
                    LOCK_NAMESPACE,
                    trip_id
                ))