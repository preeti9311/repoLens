# RepoLens – MCP Powered Codebase Assistant

![Python](https://img.shields.io/badge/Python-3.14-blue)
![MCP](https://img.shields.io/badge/MCP-FastMCP-green)
![PyPI](https://img.shields.io/pypi/v/repolens-mcp)
![Docker](https://img.shields.io/badge/Docker-Supported-2496ED)
![Pytest](https://img.shields.io/badge/Testing-Pytest-orange)


RepoLens is a local-first developer tool built using the Model Context Protocol (MCP) and FastMCP. It helps developers understand unfamiliar codebases, explore repository structures, analyze dependencies, inspect Git history, and generate structured onboarding reports through MCP-compatible AI assistants.

## Features

- Repository structure exploration
- File reading and code search with line numbers
- TODO, FIXME, and HACK detection
- Python dependency analysis
- Git commit history and diff inspection
- Pattern-based code health and security checks
- Markdown onboarding report generation
- Configurable repository access with filesystem restrictions
- Claude Desktop and MCP Inspector integration
- Docker support


## System Architecture

```mermaid
flowchart TD
    A[Developer] --> B[Claude Desktop / MCP Inspector]
    B <-->|MCP STDIO| C[RepoLens MCP Server]

    P[PyPI Package] --> C
    Q[Docker Image] --> C

    C --> D[Path Validation]
    D --> E[Local Repository]

    E --> F[Repository Exploration]
    E --> G[Code Analysis]
    E --> H[Dependency Analysis]
    E --> I[Git Analysis]

    F --> J[Tool Results]
    G --> J
    H --> J
    I --> J

    J --> C
    B -->|Generated Report| C
    C --> K[Markdown Report Storage]
```


## Installation

```bash
pip install repolens-mcp
```

## Quick Start

```bash
repolens --repo "path/to/your/repository"
```

Or run directly using uvx:

```bash
uvx --from repolens-mcp repolens --repo "path/to/your/repository"
```

## Tech Stack

Python, FastMCP, Model Context Protocol (MCP), Git, Docker, Pytest, setuptools, and uv.

## Limitations

RepoLens performs basic pattern-based code analysis and is not a comprehensive security scanner. Repository access restrictions are designed for trusted local development environments.

## Source Code

https://github.com/preeti9311/repoLens

