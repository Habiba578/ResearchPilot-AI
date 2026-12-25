# ResearchPilot AI
### Custom ReAct and Self-Reflection Academic Research Assistant

## Project Overview

ResearchPilot AI is an AI-powered academic research assistant designed to search, organize, validate, and analyze academic research papers.

The system implements a custom ReAct (Reasoning and Acting) agent architecture with a self-reflection mechanism, source validation, and error recovery.

It uses a locally running Large Language Model (LLM) through Ollama to support agent decision-making and tool selection.

## Key Features

- Search academic research papers using the OpenAlex API.
- Retrieve paper titles, authors, publication years, DOI information, and citation counts.
- Custom ReAct agent architecture.
- Local LLM integration using Ollama.
- Self-reflection to identify missing information and duplicate papers.
- Academic source validation.
- Error recovery with limited retry attempts.
- Tool execution and observation feedback.
- Research activity monitoring.
- Research history management using SQLite.
- Export research reports in PDF and JSON formats.
- Interactive Streamlit web interface.
- Automated testing using Pytest.

## Technology Stack

- Python 3.12
- Ollama
- Granite 3.3 2B
- Streamlit
- OpenAlex API
- Requests
- Pandas
- SQLite
- ReportLab
- Pytest
- Git and GitHub

## Project Architecture

The project is organized into the following modules:

- `agent/` – Custom ReAct agent, local Ollama LLM client, task planning, and tool registry.
- `tools/` – Academic paper search and other agent tools.
- `reflection/` – Self-reflection, source validation, and error recovery.
- `services/` – Supporting application services and API integration.
- `database/` – Research history and SQLite database management.
- `tests/` – Automated test cases for agent execution, API integration, reflection, recovery, and tools.
- `docs/` – Project documentation.
- `streamlit_app.py` – Main Streamlit application and user interface.

## Requirements

- Python 3.12
- Ollama installed and running locally.
- Granite 3.3 2B model downloaded through Ollama.
- Python dependencies listed in `requirements.txt`.

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ResearchPilot-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 5. Set up the local LLM

Install Ollama and download the required model:

```bash
ollama pull granite3.3:2b
```

Make sure Ollama is running before starting the application.

### 6. Run the application

```bash
streamlit run streamlit_app.py
```

## Run Automated Tests

Run the complete test suite:

```bash
python -m pytest -v
```

## Testing Status

Latest local automated test results:

- Total tests: 18
- Passed: 18
- Failed: 0

All 18 automated tests passed in the latest local test run.

## Data Source

Academic research paper data is retrieved through the OpenAlex API.

## Project Status

The core research search, custom ReAct workflow, local LLM integration, self-reflection, source validation, error recovery, research history, and report export features have been implemented.

The application and automated tests have been verified locally.

GitHub publishing and live deployment are pending.

## License

This project is developed for academic and educational purposes.