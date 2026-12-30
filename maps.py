import requests
import time


def get_coordinates(location):
    url = "https://nominatim.openstreetmap.org/search"

    params = {
        "q": location,
        "format": "json",
        "limit": 1
    }

    headers = {
        "User-Agent": "CabServiceMCP/1.0"
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=15
    )

    response.raise_for_status()
    data = response.json()

    if not data:
        return None

    latitude = float(data[0]["lat"])
    longitude = float(data[0]["lon"])

    return longitude, latitude


def get_route(start_longitude, start_latitude, end_longitude, end_latitude):

    url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{start_longitude},{start_latitude};"
        f"{end_longitude},{end_latitude}"
        f"?overview=false"
    )

    response = requests.get(url, timeout=20)
    response.raise_for_status()

    data = response.json()

    if data["code"] == "Ok":

        distance = data["routes"][0]["distance"] / 1000
        duration = data["routes"][0]["duration"] / 60

        return {
            "distance_km": round(distance, 2),
            "duration_minutes": round(duration, 2)
        }

    return {"error": "Route not found"}


def calculate_trip(pickup_location, dropoff_location):

    start_coordinates = get_coordinates(pickup_location)

    time.sleep(1)

    end_coordinates = get_coordinates(dropoff_location)

    if not start_coordinates:
        return {"error": "Pickup location not found"}

    if not end_coordinates:
        return {"error": "Dropoff location not found"}

    start_longitude, start_latitude = start_coordinates
    end_longitude, end_latitude = end_coordinates

    route_details = get_route(
        start_longitude,
        start_latitude,
        end_longitude,
        end_latitude
    )

    return route_details


if __name__ == "__main__":

    pickup = "Pune Railway Station, Pune"
    dropoff = "Shaniwar Wada, Pune"

    result = calculate_trip(pickup, dropoff)

    print("Trip Details:")
    print(result)