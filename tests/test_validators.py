"""
Unit tests for input parsers, validators, and formatters.
"""
from sortlab.utils.validators import (
    parse_and_validate_custom_input,
    format_duration,
    format_count,
    format_memory,
)


def test_parse_valid_inputs():
    res = parse_and_validate_custom_input("10, 25, 33, 48, 52")
    assert res.is_valid
    assert res.data == [10, 25, 33, 48, 52]

    # Mixed whitespace and semicolons
    res2 = parse_and_validate_custom_input("1  2; 3, 4 \n 5")
    assert res2.is_valid
    assert res2.data == [1, 2, 3, 4, 5]


def test_parse_invalid_inputs():
    # Empty
    assert not parse_and_validate_custom_input("").is_valid
    assert not parse_and_validate_custom_input("   ").is_valid

    # Non-numeric
    res = parse_and_validate_custom_input("1, 2, abc, 4, 5")
    assert not res.is_valid
    assert "Invalid number token 'abc'" in res.error_message

    # Too few elements
    res_few = parse_and_validate_custom_input("1, 2, 3", min_size=5)
    assert not res_few.is_valid
    assert "Too few elements" in res_few.error_message

    # Too many elements
    res_many = parse_and_validate_custom_input("1, 2, 3, 4, 5, 6", max_size=5)
    assert not res_many.is_valid
    assert "Too many elements" in res_many.error_message


def test_parse_negative_numbers():
    # Disallowed negative
    res1 = parse_and_validate_custom_input("10, -5, 20, 30, 40", allow_negative=False)
    assert not res1.is_valid
    assert "Negative value" in res1.error_message

    # Allowed negative
    res2 = parse_and_validate_custom_input("10, -5, 20, 30, 40", allow_negative=True)
    assert res2.is_valid
    assert res2.data == [10, -5, 20, 30, 40]


def test_format_helpers():
    assert format_count(1000000) == "1,000,000"
    assert format_memory(500) == "500 B"
    assert format_memory(2048) == "2.0 KB"
    assert format_memory(5 * 1024 * 1024) == "5.00 MB"

    assert "ns" in format_duration(50e-9)
    assert "µs" in format_duration(250e-6)
    assert "ms" in format_duration(15e-3)
    assert "s" in format_duration(2.5)
