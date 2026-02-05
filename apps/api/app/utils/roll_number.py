from __future__ import annotations

from datetime import date


def generate_roll_number(dept_code: str, sequence: int, admission_date: date | None = None) -> str:
    year = (admission_date or date.today()).year
    return f"{dept_code}-{year}-{sequence:04d}"