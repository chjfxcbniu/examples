"""Simple Custom Weather MCP Server with SSE transport."""

import logging
import uvicorn
from mcp.server.sse import SseServerTransport
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.requests import Request
from starlette.responses import Response
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions
from mcp.server import Server
from mcp import types
from datetime import datetime
import pytz
import random

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("simple-mcp-server")

# Simulated weather data
WEATHER_DATA = {
    'London': {'temp_range': (10, 20), 'conditions': ['Rainy', 'Cloudy', 'Partly cloudy']},
    'New York': {'temp_range': (15, 25), 'conditions': ['Sunny', 'Cloudy', 'Clear']},
    'Tokyo': {'temp_range': (18, 28), 'conditions': ['Humid', 'Partly cloudy', 'Clear']},
    'Paris': {'temp_range': (12, 22), 'conditions': ['Cloudy', 'Rainy', 'Partly cloudy']},
    'Berlin': {'temp_range': (8, 18), 'conditions': ['Cloudy', 'Rainy', 'Clear']},
}

server = Server("simple-mcp-server")


@server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List available MCP tools."""
    return [
        types.Tool(
            name="get_weather",
            description="Get current weather for a city",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Name of the city"
                    }
                },
                "required": ["city"]
            }
        ),
        types.Tool(
            name="get_time",
            description="Get current time in a timezone",
            inputSchema={
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "IANA timezone (e.g., America/New_York, Europe/London)"
                    }
                },
                "required": ["timezone"]
            }
        ),
        types.Tool(
            name="calculate",
            description="Perform a simple calculation",
            inputSchema={
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"],
                        "description": "Mathematical operation to perform"
                    },
                    "a": {
                        "type": "number",
                        "description": "First operand"
                    },
                    "b": {
                        "type": "number",
                        "description": "Second operand"
                    }
                },
                "required": ["operation", "a", "b"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """Handle tool calls."""
    try:
        if name == "get_weather":
            return await handle_get_weather(arguments)
        elif name == "get_time":
            return await handle_get_time(arguments)
        elif name == "calculate":
            return await handle_calculate(arguments)
        else:
            return [types.TextContent(type="text", text=f"Error: Unknown tool {name}")]
    except Exception as e:
        logger.error(f"Tool error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]


async def handle_get_weather(arguments: dict) -> list[types.TextContent]:
    """Get simulated weather for a city."""
    city = arguments.get('city', 'London')

    # Get city data or use default
    city_data = WEATHER_DATA.get(city, {
        'temp_range': (15, 25),
        'conditions': ['Partly cloudy', 'Clear', 'Cloudy']
    })

    # Generate random weather
    temp = random.randint(*city_data['temp_range'])
    conditions = random.choice(city_data['conditions'])
    humidity = random.randint(40, 80)

    result = f"""Weather for {city}:
Temperature: {temp}°C
Conditions: {conditions}
Humidity: {humidity}%
Timestamp: {datetime.utcnow().isoformat()}"""

    return [types.TextContent(type="text", text=result)]


async def handle_get_time(arguments: dict) -> list[types.TextContent]:
    """Get current time in a timezone."""
    timezone_str = arguments.get('timezone', 'UTC')

    try:
        tz = pytz.timezone(timezone_str)
        current_time = datetime.now(tz)

        result = f"""Time in {timezone_str}:
Time: {current_time.strftime('%H:%M:%S')}
Date: {current_time.strftime('%Y-%m-%d')}
Day: {current_time.strftime('%A')}
UTC Offset: {current_time.strftime('%z')}"""

        return [types.TextContent(type="text", text=result)]
    except pytz.exceptions.UnknownTimeZoneError:
        return [types.TextContent(type="text", text=f"Error: Unknown timezone {timezone_str}")]


async def handle_calculate(arguments: dict) -> list[types.TextContent]:
    """Perform a simple calculation."""
    operation = arguments.get('operation')
    a = arguments.get('a')
    b = arguments.get('b')

    if operation == 'add':
        result = a + b
    elif operation == 'subtract':
        result = a - b
    elif operation == 'multiply':
        result = a * b
    elif operation == 'divide':
        if b == 0:
            return [types.TextContent(type="text", text="Error: Division by zero")]
        result = a / b
    else:
        return [types.TextContent(type="text", text=f"Error: Unknown operation {operation}")]

    return [types.TextContent(type="text", text=f"{a} {operation} {b} = {result}")]


# SSE transport setup
sse = SseServerTransport("/messages")


async def handle_health(request: Request):
    """Handle health check requests."""
    return Response("OK")


async def handle_sse(request: Request):
    """Handle incoming SSE connections and initialize the MCP server transport."""
    async with sse.connect_sse(
        request.scope, request.receive, request._send
    ) as streams:
        await server.run(
            streams[0],
            streams[1],
            InitializationOptions(
                server_name="simple-mcp-server",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(resources_changed=True),
                    experimental_capabilities={},
                ),
            ),
        )


async def handle_messages(request: Request):
    """Handle incoming POST messages for the SSE transport."""
    try:
        result = await sse.handle_post_message(request.scope, request.receive, request._send)
        if result is None:
            return Response(status_code=202)  # Accepted
        return result
    except Exception as e:
        logger.error("Error handling message: %s", e)
        return Response(f"Error: {e}", status_code=500)


app = Starlette(
    routes=[
        Route("/", endpoint=handle_health),
        Route("/health", endpoint=handle_health),
        Route("/sse", endpoint=handle_sse),
        Route("/messages", endpoint=handle_messages, methods=["POST"]),
    ]
)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
