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

Configure `OPENROUTER_API_KEY` and `OPENROUTER_MODEL` in the environment. The
model value must identify an OpenRouter free model ending in `:free`; the
orchestration code adds the `openrouter/` provider prefix when needed.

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

## Current implementation

The DBC parser and sequential Test Engineer / QA Reviewer orchestration are
implemented. JSON and CSV report generation and the command-line entry point are
planned for a later milestone.
