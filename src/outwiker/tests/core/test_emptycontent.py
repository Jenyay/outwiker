"""Tests for the content of an empty page."""

from pathlib import Path

import pytest

from outwiker.core.config import Config
from outwiker.pages.wiki.emptycontent import EmptyContent


@pytest.fixture
def config_path(tmp_path: Path) -> str:
    return str(tmp_path / "testconfig.ini")


@pytest.fixture
def sample_text() -> str:
    return """Прикрепленные файлы:
(:attachlist:)
----
Дочерние страницы:
(:childlist:)
"""


def test_1(config_path: str, sample_text: str) -> None:
    config = Config(config_path)
    content = EmptyContent(config)

    content.content = sample_text
    assert content.content == sample_text


def test_default(config_path: str) -> None:
    config = Config(config_path)
    content = EmptyContent(config)

    # Check that there is a non-empty default value
    assert len(content.content.strip()) != 0


def test_read(config_path: str, sample_text: str) -> None:
    config = Config(config_path)
    content1 = EmptyContent(config)
    content2 = EmptyContent(config)

    content1.content = sample_text

    # Check that there is a non-empty default value
    assert content2.content == sample_text
    assert content2.content == content1.content


def test_read_2(config_path: str, sample_text: str) -> None:
    config = Config(config_path)
    content1 = EmptyContent(config)

    content1.content = sample_text

    content2 = EmptyContent(config)

    # Check that there is a non-empty default value
    assert content2.content == sample_text
    assert content2.content == content1.content
