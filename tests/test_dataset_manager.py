"""
Unit tests for DatasetService, file serialization, input parsing, and state preservation.
"""
import os
import tempfile
import pytest

from sortlab.services.dataset_service import DatasetService
from sortlab.utils.constants import DistributionType


@pytest.fixture
def service():
    """Provides a fresh DatasetService instance for tests."""
    srv = DatasetService()
    return srv


def test_custom_text_input_comma_separated(service):
    res = service.parse_and_set_custom_text("10, -5, 23, 99, 0, -42, 18, 7")
    assert res.is_valid
    assert service.current_data == [10, -5, 23, 99, 0, -42, 18, 7]
    assert service.original_data == [10, -5, 23, 99, 0, -42, 18, 7]


def test_custom_text_input_space_and_semicolon(service):
    res = service.parse_and_set_custom_text("42 -10   15; 0 \n -99 50")
    assert res.is_valid
    assert service.current_data == [42, -10, 15, 0, -99, 50]


def test_custom_text_invalid_input(service):
    # Non-numeric token
    res = service.parse_and_set_custom_text("10, 20, invalid, 40")
    assert not res.is_valid
    assert "Invalid number token" in res.error_message

    # Empty
    res_empty = service.parse_and_set_custom_text("   ")
    assert not res_empty.is_valid


def test_preservation_of_original_input(service):
    original_numbers = [100, -20, 50, 0, 85, -12]
    service.set_custom_data(original_numbers)

    # Verify initial copy
    assert service.current_data == original_numbers
    assert service.original_data == original_numbers

    # Simulate sorting/modifying current_data
    service._current_data.sort()
    assert service.current_data == [-20, -12, 0, 50, 85, 100]
    # Original data must remain untouched!
    assert service.original_data == original_numbers

    # Reset back to original
    service.reset_to_original()
    assert service.current_data == original_numbers


def test_shuffle_and_reverse(service):
    data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    service.set_custom_data(data)

    service.reverse()
    assert service.current_data == [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]

    # Shuffling changes order but preserves multiset of elements
    service.shuffle()
    assert sorted(service.current_data) == data


def test_clear_dataset(service):
    service.set_custom_data([1, 2, 3])
    service.clear()
    assert service.size == 0
    assert service.current_data == []
    assert service.original_data == []


def test_generate_distributions(service):
    for dist in DistributionType:
        res = service.generate(size=40, distribution=dist, min_val=-50, max_val=50)
        assert len(res) == 40
        assert all(-50 <= x <= 50 for x in res)


def test_save_and_load_json(service):
    sample = [42, -17, 88, 0, -5, 120]
    service.set_custom_data(sample)

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        temp_path = f.name

    try:
        # Save
        assert service.save_to_json(temp_path)

        # Clear and load back
        service.clear()
        assert service.size == 0

        load_res = service.load_from_json(temp_path)
        assert load_res.is_valid
        assert service.current_data == sample
        assert service.original_data == sample
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


def test_save_and_load_txt(service):
    sample = [-99, 15, 0, 42, -8, 200]
    service.set_custom_data(sample)

    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        temp_path = f.name

    try:
        # Save
        assert service.save_to_txt(temp_path)

        # Clear and load back
        service.clear()
        load_res = service.load_from_txt(temp_path)
        assert load_res.is_valid
        assert service.current_data == sample
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
