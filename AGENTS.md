# AGENTS.md

## Project Overview

**Project name:** DBC TestGen

**Description:** A lightweight multi-agent application that analyzes CAN DBC files and generates structured software test cases for automotive signal definitions.

**Main objective:** Demonstrate practical experience with CrewAI, multi-agent orchestration, and automotive software quality assurance.

## Technology Stack

- Python 3.11
- CrewAI
- cantools
- Pydantic
- python-dotenv
- pytest
- OpenRouter (free LLM models)

Use the existing virtual environment and do not change the Python version.

## Core Functionality

1. Load and parse CAN DBC files using cantools.
2. Extract CAN messages and their signal definitions.
3. Generate proposed test cases using CrewAI.
4. Review generated test cases using a second CrewAI agent.
5. Export the results to JSON and CSV.

## Agent Architecture

Implement only two CrewAI agents:

### 1. Test Engineer
- Analyze parsed CAN messages and signal definitions.
- Generate relevant test scenarios.
- Consider normal values, boundary conditions, and invalid values.
- Produce structured test cases.

### 2. QA Reviewer
- Review generated test cases.
- Identify missing boundary conditions and inconsistencies.
- Check whether test cases are supported by the provided DBC information.
- Suggest improvements where necessary.

Use a sequential CrewAI process.

## Technical Requirements

- Use cantools for deterministic DBC parsing.
- Keep DBC parsing independent of LLM processing.
- Use Pydantic models to validate structured test cases.
- Use OpenRouter through an OpenAI-compatible API endpoint.
- Load API credentials and model configuration from environment variables.
- Generate JSON and CSV reports.
- Handle invalid DBC files and malformed LLM outputs gracefully.

## Accuracy and Safety Constraints

- Never invent CAN messages, signals, scaling factors, offsets, or value ranges.
- Distinguish between physical and raw signal values.
- Respect signed and unsigned signal definitions.
- Do not assume that every signal has meaningful minimum and maximum physical values.
- Clearly distinguish DBC-derived facts from AI-generated recommendations.
- Generated test cases are proposed test scenarios, not validated automotive tests.
- Do not connect to real vehicles or ECUs.
- Do not transmit CAN messages.
- Do not require physical CAN hardware.

## Code Quality

- Use Python type hints.
- Prefer simple, readable, maintainable code.
- Use clear function and variable names.
- Avoid unnecessary abstractions and dependencies.
- Separate parsing, agent orchestration, validation, and report generation.
- Add error handling where appropriate.
- Write focused unit tests using pytest.

## Project Scope Restrictions

Do NOT implement:

- A web frontend or dashboard.
- A database.
- RAG or vector databases.
- Complex agent hierarchies.
- Additional agents beyond the two specified.
- LangChain or LangGraph orchestration.
- Real-time CAN communication.
- Hardware integration.
- Unnecessary DevOps infrastructure.

## Development Guidelines

- Implement the project incrementally.
- Explain architectural decisions before introducing complexity.
- Do not modify existing dependencies without justification.
- Do not rewrite working code unnecessarily.
- Run relevant tests after implementing each component.
- Do not claim functionality is implemented until it has been tested.
- Keep documentation consistent with actual implementation.

## Expected Output

Given a valid DBC file, the application should:

1. Extract CAN messages and signals.
2. Generate structured test cases.
3. Review the generated test cases.
4. Produce JSON and CSV reports.

The final implementation should remain small enough to understand, maintain, and explain during a technical interview.
