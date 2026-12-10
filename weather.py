import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Weather",
              host = "0.0.0.0",
              port = 8000,
              stateless_http = True, # Handle each request independently
              json_response = True, # Return JSON so Dify can parse it easily.
)

@mcp.tool()
def get_coordinate(city: str) -> dict:
    """search the latitude and longitude of the city"""

    response = httpx.get("https://geocoding-api.open-meteo.com/v1/search",
        params = {
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json",
        },
        timeout = 10.0,
    )
    
    response.raise_for_status()
    data = response.json()
    results = data.get("results")

    if not results:
        return {"error": f"city not found: {city}"}

    location = results[0]
    return{
        "city": location["name"],
        "latitude": location["latitude"],
        "longitude": location["longitude"],
    }



@mcp.tool()
def get_weather(latitude: float, longitude: float) -> dict:
    """get weather based on latitude and longitude"""

    response = httpx.get("https://api.open-meteo.com/v1/forecast",
        params = {
            "latitude": str(latitude),
            "longitude": str(longitude),
            "current": "temperature_2m,is_day,relative_humidity_2m,precipitation,apparent_temperature,rain,snowfall",
        },
        timeout = 10.0,
    )

    response.raise_for_status()
    data = response.json()
    current = data.get("current")

    if not current:
        return {"error": f"weather not found: {latitude}, {longitude}"}

    return{
        "latitude": latitude,
        "longitude": longitude,
        "current": current,      
    }


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
