# ResearchPilot AI – System Architecture

## 1. Overview

ResearchPilot AI is an academic research assistant built using a custom ReAct (Reasoning and Acting) agent architecture.

The system uses a locally running Granite 3.3 2B language model through Ollama to support agent decision-making and tool selection.

Academic research papers are retrieved through the OpenAlex API.

## 2. Main Components

### Agent Layer
The `agent/` module manages:
- ReAct reasoning and acting workflow.
- Task planning and execution.
- Local LLM communication through Ollama.
- Tool selection and execution.
- Observation feedback.

### Tool Layer
The `tools/` module provides:
- Academic paper search.
- Mathematical calculations.
- Other registered agent tools.

### Reflection Layer
The `reflection/` module manages:
- Search result review.
- Missing information detection.
- Duplicate paper detection.
- Source validation.
- Error recovery and retry handling.

### Services Layer
The `services/` module contains supporting application services and API integration.

### Database Layer
The `database/` module manages:
- SQLite database operations.
- Research history storage.
- Previously saved research records.

### User Interface
The main Streamlit interface is implemented in `streamlit_app.py`.

It provides:
- Dashboard.
- New Research.
- Research Explorer.
- Research Gap Analysis.
- Agent Activity.
- Reflection Monitor.
- Research Reports.

### Testing Layer
The `tests/` module contains automated tests for:
- Agent execution.
- API integration.
- Mathematical tool execution.
- Reflection.
- Error recovery.
- Tool functionality.

## 3. Execution Workflow

1. The user submits a research task through the Streamlit interface.
2. The ReAct agent receives the task.
3. The local Granite model helps determine the appropriate tool.
4. The selected tool executes the requested operation.
5. The tool observation is returned to the agent.
6. The reflection mechanism reviews the results.
7. Source validation and error recovery are applied when required.
8. The final research results are displayed.
9. Research history can be stored in SQLite and reports can be exported.

## 4. Technology Stack

- Python
- Streamlit
- Ollama
- Granite 3.3 2B
- OpenAlex API
- SQLite
- Pandas
- ReportLab
- Pytest

## 5. Architecture Design

The system follows a modular architecture in which the agent, tools, reflection, services, database, and interface have separate responsibilities.

This design supports maintainability, testing, and independent development of system components.