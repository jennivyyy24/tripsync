from services.itinerary_lock import (
    acquire_generation_lock,
    GenerationInProgressError
)


def main():

    print("=== Generation Lock Tests ===")


    # Test 1: Acquire lock

    with acquire_generation_lock(2):

        print("[PASS] Test 1: Lock acquired")


        # Test 2: Reject duplicate generation

        try:

            with acquire_generation_lock(2):

                raise AssertionError(
                    "Duplicate lock was acquired"
                )

        except GenerationInProgressError:

            print(
                "[PASS] Test 2: Duplicate lock rejected"
            )


        # Test 3: Different trip allowed

        with acquire_generation_lock(3):

            print(
                "[PASS] Test 3: Different trip allowed"
            )


    # Test 4: Lock released normally

    with acquire_generation_lock(2):

        print("[PASS] Test 4: Lock released normally")


    # Test 5: Lock released after exception

    try:

        with acquire_generation_lock(2):

            raise RuntimeError(
                "Simulated generation failure"
            )

    except RuntimeError:

        pass


    with acquire_generation_lock(2):

        print(
            "[PASS] Test 5: Lock released after exception"
        )


    print("\nALL 5 GENERATION LOCK TESTS PASSED!")


if __name__ == "__main__":

    main()