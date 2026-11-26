"""
Input validators, parsers, and string formatters for SortLab.
"""
from dataclasses import dataclass
from typing import List, Optional, Tuple
import re

from sortlab.utils.constants import MIN_ARRAY_SIZE, MAX_ARRAY_SIZE


@dataclass(frozen=True)
class ValidationResult:
    """Represents the outcome of an input parsing or validation check."""
    is_valid: bool
    error_message: str = ""
    data: Optional[List[int]] = None


def parse_and_validate_custom_input(
    raw_text: str,
    min_size: int = MIN_ARRAY_SIZE,
    max_size: int = MAX_ARRAY_SIZE,
    allow_negative: bool = True
) -> ValidationResult:
    """
    Parses a user-entered text sequence (comma, space, or newline separated) into a list of integers.
    Performs bounds, type, and size validation.
    """
    if not raw_text or not raw_text.strip():
        return ValidationResult(is_valid=False, error_message="Input cannot be empty.")

    # Split by commas, semicolons, whitespace, or newlines
    tokens = re.split(r'[\s,;]+', raw_text.strip())
    tokens = [t for t in tokens if t]  # remove empty tokens

    if not tokens:
        return ValidationResult(is_valid=False, error_message="No numeric values found in input.")

    parsed: List[int] = []
    for idx, token in enumerate(tokens):
        try:
            val = int(token)
            if not allow_negative and val < 0:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"Negative value '{val}' at item #{idx+1} is not supported for this algorithm."
                )
            parsed.append(val)
        except ValueError:
            return ValidationResult(
                is_valid=False,
                error_message=f"Invalid number token '{token}' at item #{idx+1}. Only integers are supported."
            )

    if len(parsed) < min_size:
        return ValidationResult(
            is_valid=False,
            error_message=f"Too few elements: got {len(parsed)}, minimum required is {min_size}."
        )

    if len(parsed) > max_size:
        return ValidationResult(
            is_valid=False,
            error_message=f"Too many elements: got {len(parsed)}, maximum allowed is {max_size}."
        )

    return ValidationResult(is_valid=True, data=parsed)


def format_duration(seconds: float) -> str:
    """Formats a duration in seconds into human-readable nanoseconds, microseconds, milliseconds, or seconds."""
    if seconds < 0:
        return "0.00 ns"
    if seconds < 1e-6:
        return f"{seconds * 1e9:.2f} ns"
    if seconds < 1e-3:
        return f"{seconds * 1e6:.2f} µs"
    if seconds < 1.0:
        return f"{seconds * 1e3:.2f} ms"
    return f"{seconds:.3f} s"


def format_count(count: int) -> str:
    """Formats an integer with comma separators for clean readability."""
    return f"{count:,}"


def format_memory(bytes_val: int) -> str:
    """Formats raw bytes into B, KB, MB."""
    if bytes_val < 1024:
        return f"{bytes_val} B"
    elif bytes_val < 1024 * 1024:
        return f"{bytes_val / 1024:.1f} KB"
    else:
        return f"{bytes_val / (1024 * 1024):.2f} MB"
