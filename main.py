from mcp.server.fastmcp import FastMCP

from booking import CabBookingService
from maps import calculate_trip

import os

mcp = FastMCP(
    "cab-service",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8000))
)

cab_service = CabBookingService()


@mcp.tool()
def book_cab(pickup_location: str, dropoff_location: str):

    """
    Book a cab and calculate the route distance and travel time.
    """

    route_details = calculate_trip(pickup_location, dropoff_location)

    if "error" in route_details:
        return route_details

    booking_id, driver_id = cab_service.book_cab(
        pickup_location,
        dropoff_location
    )

    cab_service.bookings[booking_id]["route_details"] = route_details

    booking_details = cab_service.bookings[booking_id].copy()

    booking_details["booking_time"] = booking_details["booking_time"].isoformat()

    return {
        "booking_id": booking_id,
        "booking_details": booking_details,
        "driver_details": cab_service.drivers[driver_id]
    }


@mcp.tool()
def cancel_cab(booking_id: str):

    """
    Cancel an existing cab booking.
    """

    success = cab_service.cancel_cab(booking_id)

    return success


@mcp.tool()
def get_driver_details(booking_id: str):

    """
    Get driver details using booking ID.
    """

    return cab_service.get_driver_details(booking_id)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")