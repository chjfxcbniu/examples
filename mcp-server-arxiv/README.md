# ArXiv MCP Server

This example demonstrates how to deploy the [ArXiv MCP server](https://github.com/blazickjp/arxiv-mcp-server) on Unikraft Cloud.

The ArXiv MCP Server connects AI tools to the arXiv research repository, giving AI agents and assistants the ability to:

* Search for papers with filters for date ranges and categories
* Download and read paper content
* List downloaded papers
* Analyze papers using specialized prompts.

## Running on Unikraft Cloud

To run this MCP server on Unikraft Cloud:

1. Install the [`kraft` CLI tool](https://unikraft.org/docs/cli/install) and a container runtime engine (for example, Docker).

1. Clone the [`examples` repository](https://github.com/unikraft-cloud/examples) and `cd` into the `examples/mcp-server-arxiv/` directory:

```bash
git clone https://github.com/unikraft-cloud/examples
cd examples/mcp-server-arxiv/
```

Make sure to log into Unikraft Cloud by setting your token and a [metro](https://unikraft.com/docs/platform/metros) close to you.
This guide uses `fra` (Frankfurt, 🇩🇪):

```bash
export UKC_TOKEN=your-token-here
export UKC_METRO=fra
```

When done, invoke the following command to deploy this app on Unikraft Cloud:

```bash
kraft cloud deploy -p 443:8080 -M 1024 .
```

The output shows your instance details:

```ansi
[●] Deployed successfully!
 │
 ├─────── name: mcp-arxiv-l7l24
 ├─────── uuid: 1a721bb8-4472-4149-9870-789b1df5f80a
 ├────── metro: https://api.fra.unikraft.cloud/v1
 ├────── state: starting
 ├───── domain: https://billowing-breeze-nuusy7l2.fra.unikraft.app
 ├────── image: mcp-arxiv@sha256:ea1e677ccc03628a3e7d57a4cd41118e3d2a631bcb2c34203bb9b175e7977f00 
 ├───── memory: 1024 MiB
 ├──── service: billowing-breeze-nuusy7l2
 ├─ private ip: 10.0.1.149
 └─────── args: /usr/bin/python3 /src/server.py
```

In this case, the instance name is `mcp-arxiv-l7l24` and the service `billowing-breeze-nuusy7l2`.
They're different for each run.

For testing, you can use the example client included in this directory. First, [install `uv`](https://docs.astral.sh/uv/getting-started/installation/#__tabbed_1_2) if you haven't already, then run:

```bash
uv run client.py
```

```bash
Connecting to https://billowing-breeze-nuusy7l2.fra.unikraft.app/sse...

--- Listing Tools ---
- search_papers: Search for papers on arXiv with advanced filtering and query optimization.
...
```

You can list information about the instance by running:

```bash
kraft cloud instance list
```

```ansi
NAME             FQDN                                        STATE    STATUS   IMAGE                                                              MEMORY   VCPUS  ARGS                             BOOT TIME
mcp-arxiv-l7l24  billowing-breeze-nuusy7l2.fra.unikraft.app  standby  standby  mcp-arxiv@sha256:ea1e677ccc03628a3e7d57a4cd41118e3d2a631bcb2c3...  1.0 GiB  1      /usr/bin/python3 /src/server.py  213.07 ms
```

When done, you can delete the instance with:

```bash
kraft cloud instance remove mcp-arxiv-l7l24
```

## Using volumes

You can use [volumes](https://unikraft.com/docs/platform/volumes) for data persistence.
For that you would first create a volume:

```console
kraft cloud volume create --name mcp-arxiv-data --size 500
```

Then start the MCP server instance and mount that volume (while specifying the storage path):

```console
kraft cloud deploy -v mcp-arxiv-data:/volume -p 443:8080 -M 1024 . --storage-path /volume
```

## Available tools

The ArXiv MCP Server provides the following tools:

* **search_papers**: Query arXiv papers with filters for date ranges and categories
* **download_paper**: Download a paper by its arXiv ID
* **list_papers**: View all downloaded papers
* **read_paper**: Access the content of a downloaded paper

## Learn more

* [ArXiv MCP Server Documentation](https://github.com/blazickjp/arxiv-mcp-server)
* [Model Context Protocol](https://modelcontextprotocol.io/)
* [Unikraft Cloud Documentation](https://unikraft.com/docs/)
* [Building `Dockerfile` Images with `Buildkit`](https://unikraft.org/guides/building-dockerfile-images-with-buildkit)
