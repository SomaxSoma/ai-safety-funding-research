"""Rebuild every output from data/raw and data/manual, in order. Fetching is separate: uv run python -m src.fetch.

Usage: uv run python -m src.run
"""

from src import aggregate, careers, classify, forecast, parse, report, validate

STEPS = (parse, classify, aggregate, validate, forecast, careers, report)


def main() -> None:
    for step in STEPS:
        print(f"== {step.__name__}")
        step.main()


if __name__ == "__main__":
    main()
