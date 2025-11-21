# Custom MCP Server

This example demonstrates how to build a minimal custom MCP (Model Context Protocol) server from scratch using the official MCP library.

This is a great starting point for building your own custom MCP servers with business-specific tools and logic.

## Running on Unikraft Cloud

To run this MCP server on Unikraft Cloud:

1. Install the [`kraft` CLI tool](https://unikraft.org/docs/cli/install) and a container runtime engine (for example, Docker).

1. Clone the [`examples` repository](https://github.com/unikraft-cloud/examples) and `cd` into the `examples/mcp-server-simple/` directory:

```bash
git clone https://github.com/unikraft-cloud/examples
cd examples/mcp-server-simple/
```

Make sure to log into Unikraft Cloud by setting your token and a [metro](https://unikraft.com/docs/platform/metros) close to you.
This guide uses `fra` (Frankfurt, 🇩🇪):

```bash
export UKC_TOKEN=your-token-here
export UKC_METRO=fra
```

When done, invoke the following command to deploy this app on Unikraft Cloud:

```bash
kraft cloud deploy -p 443:8080 -M 512 .
```

The output shows your instance details:

```ansi
[●] Deployed successfully!
 │
 ├────── name: mcp-simple-bbdcb
 ├────── uuid: e87d3591-3497-4f30-bd76-1dc886059647
 ├───── metro: https://api.fra.unikraft.cloud/v1
 ├───── state: running
 ├──── domain: https://cool-paper-b6mht7jv.fra.unikraft.app
 ├───── image: mcp-simple@sha256:cbbfb441ee313a6c7c0de571e9002f0f6031312e203ffb6be3b8f4950df3bc20
 ├─ boot time: 145.96 ms
 ├──── memory: 512 MiB
 ├─── service: cool-paper-b6mht7jv
 ├ private ip: 10.0.0.193
 └────── args: /usr/bin/python3 /src/server.py
```

In this case, the instance name is `mcp-simple-bbdcb` and the service `cool-paper-b6mht7jv`.
They're different for each run.

For testing, you can use the example client included in this directory. First, [install `uv`](https://docs.astral.sh/uv/getting-started/installation/#__tabbed_1_2) if you haven't already, then run:

```bash
uv run client.py
```

```bash
Connecting to https://cool-paper-b6mht7jv.fra.unikraft.app/sse...

--- Listing Tools ---
- get_weather: Get current weather for a city
- get_time: Get current time in a timezone
- calculate: Perform a simple calculation
...
```

You can list information about the instance by running:

```bash
kraft cloud instance list
```

```ansi
NAME              FQDN                                  STATE    STATUS   IMAGE                                        MEMORY   VCPUS  ARGS                             BOOT TIME
mcp-simple-bbdcb  cool-paper-b6mht7jv.fra.unikraft.app  standby  standby  mcp-simple@sha256:cbbfb441ee313a6c7c0de5...  512 MiB  1      /usr/bin/python3 /src/server.py  9.15 ms
```

When done, you can delete the instance with:

```bash
kraft cloud instance remove mcp-simple-bbdcb
```

## Available tools

This MCP Server provides the following tools:

* **get_weather**: Get simulated weather for a city
* **get_time**: Get current time in a timezone
* **calculate**: Perform basic arithmetic operations (add, subtract, multiply, divide)

## Building your own tools

This example shows the basic structure of an MCP server using the official Python MCP library. To add your own tools:

1. **Define the tool** in the `list_tools()` function with a `Tool` object including:
   * `name`: Unique identifier
   * `description`: What the tool does
   * `inputSchema`: JSON schema for parameters

1. **Implement the tool** in the `call_tool()` function:
   * Match the tool name
   * Process arguments
   * Return results as `TextContent`

1. **Test locally** before deploying:

   ```bash
   pip install -r requirements.txt
   python3 server.py
   ```

## Architecture

The server uses the official MCP library with SSE transport:

* **MCP Library**: Official Python implementation
* **SSE Transport**: Server-Sent Events for real-time communication
* **Starlette/Uvicorn**: Async web framework
* **Stateless**: Each request is independent

This makes it compatible with all MCP clients and provides:

* Standard MCP protocol support
* Efficient streaming communication
* Easy deployment to any platform

## Learn more

* [MCP Documentation](https://modelcontextprotocol.io/)
* [Building MCP Servers](https://modelcontextprotocol.io/docs/building-servers)
* [Unikraft Cloud Documentation](https://unikraft.com/docs/)
* [Building `Dockerfile` Images with `Buildkit`](https://unikraft.org/guides/building-dockerfile-images-with-buildkit)
