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


## Available MCP Tools

RepoLens provides nine MCP tools for repository exploration, code analysis, and developer onboarding.

| Tool | Description |
|------|-------------|
| `get_project_structure` | Explore the repository structure while excluding restricted directories. |
| `read_file` | Read authorized source files within the configured repository. |
| `search_code` | Search Python code using keywords and return matching line numbers. |
| `find_todos` | Identify TODO, FIXME, and HACK comments. |
| `analyze_dependencies` | Analyze dependencies from requirements.txt and pyproject.toml. |
| `get_git_history` | Retrieve Git commit history with author, date, and message. |
| `get_git_diff` | Inspect uncommitted changes or the latest commit diff. |
| `scan_code` | Detect potential code quality and security issues using predefined patterns. |
| `save_report` | Save AI-generated onboarding reports as Markdown files. |


## Project Demonstration

### MCP Inspector
![MCP Inspector](assets/mcp-inspector.png)

### Claude Desktop Integration
![Claude Integration](assets/claude-integration.png)

### Code Health Analysis
![Code Analysis](assets/code-analysis.png)

### Developer Onboarding Report
![Onboarding Report](assets/onboarding-report.png)

### PyPI Distribution
![PyPI Package](assets/pypi-package.png)

### Docker Hub Distribution
![Docker Hub](assets/docker-hub.png)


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

