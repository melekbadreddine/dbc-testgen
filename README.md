# dbc-testgen

A small Python application for extracting CAN signal definitions from DBC files
and generating proposed QA test cases. Generated cases are recommendations and
are not validated automotive tests. The application does not communicate with
vehicles or CAN hardware.

## Requirements

- Python 3.11
- Dependencies declared in `pyproject.toml`

The package uses OpenRouter through an OpenAI-compatible endpoint. API credentials
and model settings will be read from environment variables by the orchestration
component. Do not commit secrets or `.env` files.

## Development

Use the project virtual environment. Install the project and development extra
when dependency installation is authorized:

```sh
python -m pip install -e '.[dev]'
```

Run the focused test suite with:

```sh
pytest
```

## Status

The parser foundation is being implemented first. Agent orchestration and report
generation will be added in later milestones.
