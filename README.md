# OpenDAO Bot (OpenBot)

OpenDAO Bot is a modular, extensible platform designed to facilitate the
exploration, analysis, and visualization of social science indicators and public
data. The project leverages a chatbot-driven interface to democratize access to
complex datasets, making them accessible to a wider audience.

> **Disclaimer:** This project is a work in progress and the result of my thesis
> work for the
> [Master in Social Data Science](https://sds.sociologia.unimib.it) at the
> University of Milano-Bicocca.

## Features

- **Chatbot Interface**: Interact with public data and social science indicators
  through a conversational agent.
- **API Server**: RESTful API for data access, manipulation, and integration
  with external services.
- **Knowledge Base**: Structured and unstructured knowledge sources, including
  markdown and JSON files.
- **Visualization**: Tools for generating charts, diagrams, and reports.
- **Extensible Workflow**: Modular architecture for adding new data sources,
  indicators, and analysis workflows.

![OpenBot Diagram](_assets/diagram.png)

## Project Structure

```sh
├── app/
│   └── openbot/
│       ├── api/                # API endpoints and models
│       ├── agent/              # Core agent logic (context, extraction, coordination)
│       ├── knowledge/          # Knowledge base files (markdown, JSON)
│       ├── workflow/           # Workflow and analysis modules
│       ├── api_server.py       # Main API server entrypoint
│       ├── config.py           # Configuration file
│       ├── load_knowledge.py   # Knowledge base loader
│       ├── playground.py       # Interactive playground for testing
│       ├── plot_server.py      # Plotting server for generating visualizations
│       └── start.py            # Application launcher
├── README.md                   # Project documentation
├── pyproject.toml              # Python project configuration
└── uv.lock                     # Dependency lock file
```

## Getting Started

### Prerequisites

- Python 3.11+ (3.13 tested)
- [uv](https://github.com/astral-sh/uv) for dependency management
- (Optional) Jupyter for data exploration

### Installation

#### Clone the repository

```sh
git clone https://github.com/domingoscisci/opendao-bot.git
cd opendao-bot
```

#### Install dependencies

```sh
uv pip install -r pyproject.toml
```

#### Import data in DuckDB

```python
import duckdb

with duckdb.connect("data/opendao.duckdb") as conn:
    conn.execute("""
    CREATE TABLE IF NOT EXISTS data AS
    SELECT * FROM read_parquet('data.parquet');
    """)
```

#### Set up environment variables and configuration

Add `app/openbot/.env` with your OpenAPI key.

### Running the Application

**First time only**, initialize the knowledge base:

```sh
cd app/openbot
uv run load_knowledge.py
```

Then start the main API server:

```sh
cd app/openbot
uv run start.py
```

## License

This project is licensed under the
[GNU General Public License v3.0 (GPLv3)](https://www.gnu.org/licenses/gpl-3.0.html).
