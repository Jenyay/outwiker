"""Common fixtures for the actions tests."""

from collections.abc import Iterator

import pytest

from outwiker.gui.tester import Tester


@pytest.fixture(autouse=True)
def reset_dialog_tester() -> Iterator[None]:
    """Dialog tester without the planned results before and after the test."""
    Tester.dialogTester.clear()

    yield

    Tester.dialogTester.clear()
