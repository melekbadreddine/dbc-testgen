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

Add your API key to the ignored `.env` file. `OPENROUTER_MODEL` selects the Test
Engineer model; optional `OPENROUTER_REVIEW_MODEL` selects the QA Reviewer model.
Both model IDs must identify OpenRouter free models ending in `:free`. If the
review model is empty or unset, both agents use `OPENROUTER_MODEL`.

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

## Usage

After installing the project, run:

```sh
dbc-testgen path/to/input.dbc --output-dir reports
```

The command writes `test_cases.json` with reviewed cases and review findings, and
`test_cases.csv` with one row per proposed case. Both files label cases as
proposed; they are not validated automotive tests.
