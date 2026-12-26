# ResearchPilot AI
### Custom ReAct and Self-Reflection Academic Research Assistant

## Project Overview

ResearchPilot AI is an AI-powered academic research assistant designed to search, organize, validate, and analyze academic research papers.

The system implements a custom ReAct (Reasoning and Acting) agent architecture with a self-reflection mechanism, academic source validation, and error recovery.

It uses a locally running Large Language Model (LLM) through Ollama to support agent decision-making and tool selection.

## Key Features

- Search academic research papers using the OpenAlex API.
- Retrieve paper titles, authors, publication years, DOI information, and citation counts.
- Custom ReAct agent architecture without relying on LangChain for the agent workflow.
- Local LLM integration using Ollama and Granite 3.3 2B.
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
- OpenAlex API key.

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Habiba578/ResearchPilot-AI.git
cd ResearchPilot-AI
```

### 2. Create a Virtual Environment

```powershell
python -m venv venv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file from the example:

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Add your OpenAlex API key and Ollama configuration to the `.env` file:

```env
OPENALEX_API_KEY=your_openalex_api_key_here

OLLAMA_MODEL=granite3.3:2b
OLLAMA_BASE_URL=http://localhost:11434
```

Keep your `.env` file private. Never upload API keys or secrets to GitHub.

### 6. Set Up the Local LLM

Install Ollama and download the required Granite model:

```bash
ollama pull granite3.3:2b
```

Make sure Ollama is running before starting the application.

### 7. Run the Application

```bash
streamlit run streamlit_app.py
```

The application will open in your browser.

## Run Automated Tests

Run the complete test suite using:

```bash
python -m pytest -v
```

## Testing Status

Latest verified local automated test results:

- Total tests: 18
- Passed: 18
- Failed: 0

All 18 automated tests passed in the latest local test run.

The application has also been tested locally with Ollama and Granite 3.3 2B.

## Data Source

Academic research paper data is retrieved through the OpenAlex API.

The application uses this data to retrieve and analyze academic paper information, including titles, authors, publication years, DOI information, and citation counts.

## Deployment

The project source code is available on GitHub:

https://github.com/Habiba578/ResearchPilot-AI

A public Streamlit deployment is available for demonstrating the application's user interface.

**Live Application:** https://researchpilot-ai-jut32ap6eso6sfz74cvad2.streamlit.app/
**Local LLM Requirement:** Full AI functionality using Granite 3.3 2B requires Ollama to be installed and running on the local machine. The public Streamlit deployment cannot directly access the Ollama instance running on the developer's local computer.

## Project Status

ResearchPilot AI has been successfully implemented and tested locally.

The completed project includes:

- Custom ReAct agent architecture.
- Local LLM integration using Ollama and Granite 3.3 2B.
- Tool execution with observation feedback.
- Self-reflection and source validation.
- Error recovery with limited retry attempts.
- Research history management using SQLite.
- Research report generation and export.
- Interactive Streamlit user interface.
- Automated test coverage.

The source code is published on GitHub, and the public interface is deployed through Streamlit Community Cloud.

## Academic Use

This project is developed for academic and educational purposes.