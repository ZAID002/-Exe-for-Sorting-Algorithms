"""
Dataset management service for SortLab.
Handles generation, custom input ingestion, serialization (JSON/TXT),
preservation of original datasets, and transformations (shuffle, reverse, reset).
"""
import json
import os
import random
from typing import Any, Dict, List, Optional
from PySide6.QtCore import QObject, Signal

from sortlab.core.dataset import DatasetGenerator, get_dataset_summary
from sortlab.utils.constants import DistributionType, DEFAULT_MIN_VAL, DEFAULT_MAX_VAL, DEFAULT_ARRAY_SIZE
from sortlab.utils.validators import parse_and_validate_custom_input, ValidationResult
from sortlab.utils.logger import get_logger

logger = get_logger("DatasetService")


class DatasetService(QObject):
    """
    Central dataset coordinator.
    Always maintains an immutable copy of `original_data` so multiple algorithms
    can be benchmarked or visualized against the exact same initial numbers.
    """
    # Emits (current_data, summary_dict)
    dataset_changed = Signal(list, dict)

    _instance: Optional['DatasetService'] = None

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._original_data: List[int] = []
        self._current_data: List[int] = []
        self._distribution_name: str = "Random"

        # Generate a default dataset on startup
        self.generate(
            size=DEFAULT_ARRAY_SIZE,
            distribution=DistributionType.RANDOM,
            min_val=DEFAULT_MIN_VAL,
            max_val=DEFAULT_MAX_VAL
        )

    @classmethod
    def instance(cls) -> 'DatasetService':
        if cls._instance is None:
            cls._instance = DatasetService()
        return cls._instance

    @property
    def current_data(self) -> List[int]:
        """Returns a copy of the active working dataset."""
        return list(self._current_data)

    @property
    def original_data(self) -> List[int]:
        """Returns a copy of the preserved original dataset."""
        return list(self._original_data)

    @property
    def size(self) -> int:
        return len(self._current_data)

    @property
    def distribution_name(self) -> str:
        return self._distribution_name

    def generate(
        self,
        size: int = DEFAULT_ARRAY_SIZE,
        distribution: DistributionType = DistributionType.RANDOM,
        min_val: int = DEFAULT_MIN_VAL,
        max_val: int = DEFAULT_MAX_VAL,
        seed: Optional[int] = None
    ) -> List[int]:
        """Generates and sets a new dataset from distribution rules."""
        if min_val > max_val:
            min_val, max_val = max_val, min_val

        data = DatasetGenerator.generate(
            size=size,
            distribution=distribution,
            min_val=min_val,
            max_val=max_val,
            seed=seed
        )
        self._distribution_name = distribution.display_name
        self._set_data(data)
        logger.info(f"Generated new dataset: {size} elements, distribution={distribution.value}.")
        return self.current_data

    def set_custom_data(self, data: List[int], distribution_name: str = "Custom Input") -> None:
        """Sets a pre-validated custom list of integers."""
        self._distribution_name = distribution_name
        self._set_data(data)
        logger.info(f"Set custom dataset of size {len(data)}.")

    def parse_and_set_custom_text(
        self,
        raw_text: str,
        min_size: int = 1,
        max_size: int = 2000
    ) -> ValidationResult:
        """
        Parses comma-, space-, or newline-separated integers from user text,
        validates them, and updates the active dataset if valid.
        """
        res = parse_and_validate_custom_input(
            raw_text=raw_text,
            min_size=min_size,
            max_size=max_size,
            allow_negative=True
        )
        if res.is_valid and res.data is not None:
            self.set_custom_data(res.data, distribution_name="Manual User Input")
        return res

    def shuffle(self) -> None:
        """Shuffles the active dataset and sets it as the new baseline."""
        if not self._current_data:
            return
        shuffled = list(self._current_data)
        random.shuffle(shuffled)
        self._distribution_name = "Shuffled"
        self._set_data(shuffled)
        logger.info("Shuffled dataset.")

    def reverse(self) -> None:
        """Reverses the order of current data."""
        if not self._current_data:
            return
        reversed_data = list(self._current_data[::-1])
        self._distribution_name = "Reversed"
        self._set_data(reversed_data)
        logger.info("Reversed dataset.")

    def reset_to_original(self) -> None:
        """Restores the working dataset to match the preserved original input."""
        self._current_data = list(self._original_data)
        self._notify_changed()
        logger.info("Reset dataset to original baseline.")

    def clear(self) -> None:
        """Clears both current and original datasets."""
        self._original_data = []
        self._current_data = []
        self._distribution_name = "Empty"
        self._notify_changed()
        logger.info("Cleared dataset.")

    def save_to_json(self, filepath: str, description: str = "") -> bool:
        """Saves current dataset and metadata to a JSON file."""
        try:
            payload = {
                "name": os.path.basename(filepath),
                "description": description,
                "size": len(self._current_data),
                "distribution": self._distribution_name,
                "data": self._current_data,
                "summary": self.get_summary()
            }
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            logger.info(f"Dataset successfully saved to JSON: {filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to save dataset to JSON {filepath}: {e}")
            return False

    def load_from_json(self, filepath: str) -> ValidationResult:
        """Loads and validates a dataset from a JSON file."""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                payload = json.load(f)

            if isinstance(payload, list):
                raw_data = payload
                dist_name = "Loaded from JSON"
            elif isinstance(payload, dict) and "data" in payload:
                raw_data = payload["data"]
                dist_name = payload.get("distribution", "Loaded from JSON")
            else:
                return ValidationResult(is_valid=False, error_message="JSON file must contain an array or a 'data' field.")

            # Validate list of integers
            data: List[int] = []
            for idx, item in enumerate(raw_data):
                try:
                    data.append(int(item))
                except (ValueError, TypeError):
                    return ValidationResult(
                        is_valid=False,
                        error_message=f"Invalid non-integer item '{item}' at index {idx}."
                    )

            if not data:
                return ValidationResult(is_valid=False, error_message="Dataset in JSON is empty.")

            self.set_custom_data(data, distribution_name=dist_name)
            logger.info(f"Successfully loaded {len(data)} items from JSON {filepath}")
            return ValidationResult(is_valid=True, data=data)

        except Exception as e:
            logger.error(f"Error loading JSON {filepath}: {e}")
            return ValidationResult(is_valid=False, error_message=f"Failed to read file: {e}")

    def save_to_txt(self, filepath: str) -> bool:
        """Saves current numbers as a comma-separated text file."""
        try:
            text = ", ".join(str(x) for x in self._current_data)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(text)
            logger.info(f"Dataset successfully saved to TXT: {filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to save TXT {filepath}: {e}")
            return False

    def load_from_txt(self, filepath: str) -> ValidationResult:
        """Loads and parses a dataset from a text file."""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            res = self.parse_and_set_custom_text(content)
            if res.is_valid:
                self._distribution_name = f"Loaded from {os.path.basename(filepath)}"
                self._notify_changed()
            return res
        except Exception as e:
            logger.error(f"Error loading TXT {filepath}: {e}")
            return ValidationResult(is_valid=False, error_message=f"Failed to read file: {e}")

    def get_summary(self) -> Dict[str, Any]:
        """Returns statistical profile of the current dataset."""
        summary = get_dataset_summary(self._current_data)
        summary["distribution_name"] = self._distribution_name
        return summary

    def _set_data(self, data: List[int]) -> None:
        """Internal setter updating both current and original baseline."""
        self._original_data = list(data)
        self._current_data = list(data)
        self._notify_changed()

    def _notify_changed(self) -> None:
        """Dispatches Qt signal notifying subscribers of dataset updates."""
        self.dataset_changed.emit(self.current_data, self.get_summary())
