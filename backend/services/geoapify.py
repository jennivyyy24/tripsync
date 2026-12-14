import os
import time
import logging
import requests
from dotenv import load_dotenv
logger = logging.getLogger(__name__)

load_dotenv()

GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")
PLACE_DETAILS_URL = "https://api.geoapify.com/v2/place-details"

GEOCODING_URL = "https://api.geoapify.com/v1/geocode/search"
PLACES_URL = "https://api.geoapify.com/v2/places"

MAX_REQUEST_ATTEMPTS = 2
REQUEST_TIMEOUT = 15
RETRY_DELAY = 1

RETRYABLE_STATUS_CODES = {
    500, 502, 503, 504
}

CATEGORY_MAP = {
    "attractions": "tourism.attraction,tourism.sights",
    "restaurants": "catering.restaurant",
    "cafes": "catering.cafe",
    "shopping": "commercial.shopping_mall",
    "museums": "entertainment.museum",
    "parks": "leisure.park",
    "entertainment": "entertainment",
    "culture": "entertainment.culture,tourism.sights"
}


class PlacesServiceError(Exception):
    pass


def geoapify_request(url, params):
    if not GEOAPIFY_API_KEY:
        raise PlacesServiceError(
            "Geoapify API key is not configured"
        )

    params = {
        **params,
        "apiKey": GEOAPIFY_API_KEY
    }

    for attempt in range(1, MAX_REQUEST_ATTEMPTS + 1):
        retryable = False

        try:
            response = requests.get(
                url,
                params=params,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()
            return response.json()

        except requests.Timeout:
            retryable = True
            error_message = "Place service request timed out"

            logger.warning(
                "Geoapify timeout: endpoint=%s, attempt=%s",
                url,
                attempt
            )

        except requests.HTTPError as err:
            status = (
                err.response.status_code
                if err.response is not None
                else None
            )

            retryable = status in RETRYABLE_STATUS_CODES
            error_message = "Unable to retrieve data from Geoapify"

            logger.warning(
                "Geoapify HTTP error: endpoint=%s, "
                "status=%s, attempt=%s",
                url,
                status,
                attempt
            )

        except requests.ConnectionError:
            retryable = True
            error_message = "Unable to connect to Geoapify"

            logger.warning(
                "Geoapify connection error: "
                "endpoint=%s, attempt=%s",
                url,
                attempt
            )

        except (requests.RequestException, ValueError) as err:
            error_message = "Unable to retrieve data from Geoapify"

            logger.warning(
                "Geoapify request failed: endpoint=%s, "
                "error_type=%s, attempt=%s",
                url,
                type(err).__name__,
                attempt
            )

        if retryable and attempt < MAX_REQUEST_ATTEMPTS:
            logger.info(
                "Retrying Geoapify request: endpoint=%s",
                url
            )

            time.sleep(RETRY_DELAY)
            continue

        raise PlacesServiceError(error_message) from None

def geocode_destination(destination):
    data = geoapify_request(
        GEOCODING_URL,
        {
            "text": destination,
            "format": "json",
            "limit": 1,
            "lang": "en"
        }
    )

    results = data.get("results", [])

    if not results:
        return None

    location = results[0]

    return {
        "name": location.get("formatted", destination),
        "latitude": location["lat"],
        "longitude": location["lon"],
        "place_id": location.get("place_id")
    }


def search_places(destination, category, query=""):
    if category not in CATEGORY_MAP:
        raise ValueError("Invalid place category")

    location = geocode_destination(destination)

    if not location:
        return None

    lat = location["latitude"]
    lon = location["longitude"]

    params = {
        "categories": CATEGORY_MAP[category],
        "filter": f"circle:{lon},{lat},10000",
        "bias": f"proximity:{lon},{lat}",
        "limit": 20,
        "lang": "en"
    }

    if query:
        params["name"] = query

    data = geoapify_request(PLACES_URL, params)

    places = []
    seen_ids = set()

    for feature in data.get("features", []):
        properties = feature.get("properties", {})

        place_id = properties.get("place_id")
        name = properties.get("name")

        # Skip unnamed or duplicate places
        if not place_id or not name or place_id in seen_ids:
            continue

        seen_ids.add(place_id)

        places.append({
            "external_place_id": place_id,
            "source": "geoapify",
            "name": name,
            "address": properties.get("formatted"),
            "category": category,
            "categories": properties.get("categories", []),
            "latitude": properties.get("lat"),
            "longitude": properties.get("lon"),
            "estimated_cost": None,
            "cost_source": None
        })

    return {
        "destination": location,
        "places": places
    }

def get_place_details(place_id):
    data = geoapify_request(
        PLACE_DETAILS_URL,
        {
            "id": place_id,
            "features": "details",
            "lang": "en"
        }
    )

    for feature in data.get("features", []):
        properties = feature.get("properties", {})

        if properties.get("feature_type") != "details":
            continue

        if not properties.get("name"):
            continue

        if not properties.get("place_id"):
            continue

        return {
            "external_place_id": place_id,
            "source": "geoapify",
            "name": properties["name"],
            "address": properties.get("formatted"),
            "latitude": properties.get("lat"),
            "longitude": properties.get("lon")
        }

    features = data.get("features", [])

    logger.warning(
        "Geoapify verification failed: "
        "place_id=%s, feature_count=%s, feature_types=%s",
        place_id,
        len(features),
        [
            feature.get("properties", {}).get("feature_type")
            for feature in features
        ]
    )

    return None