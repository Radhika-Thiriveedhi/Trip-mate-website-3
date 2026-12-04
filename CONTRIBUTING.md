# Contributing to TripMate

Thank you for helping improve **TripMate** across itinerary planning, hotel availability, package booking, and financial analytics.

## Development Workflow

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   pip install -r requirements.txt
   ```
2. Run the full test suite before opening any pull request:
   ```bash
   python -m pytest -v
   ```
3. Run the automated route & API health probe:
   ```bash
   python scripts/verify_platform.py
   ```

## Branching & Pull Request Standards

- Branch directly from `main` using descriptive prefixes (`feat/...`, `fix/...`, `refactor/...`, `test/...`, `docs/...`, `ci/...`).
- Keep commits small, single-purpose, and formatted with Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`, `refactor:`, `ci:`).
- Ensure every new service rule or Flask route enforces server-side authorization and has passing automated tests under `tests/`.
- Preserve in-memory SQLite isolation (`create_app('testing')`) across all tests so `instance/tripmate.db` is never mutated by test runs.
