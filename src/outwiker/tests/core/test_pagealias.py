"""Tests for the page alias."""

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest

from outwiker.api.core.tree import (
    WikiDocument,
    WikiPage,
    createNotesTree,
    loadNotesTree,
)
from outwiker.core.application import Application
from outwiker.core.exceptions import ReadonlyException
from outwiker.pages.text.textpage import TextPageFactory


@dataclass
class Env:
    """Application with the wiki and the page under test, with update tracking."""

    application: Application
    wikiroot: WikiDocument
    page: WikiPage
    path: Path
    update_count: int = 0
    update_sender: WikiPage | None = None


@pytest.fixture
def env(tmp_path: Path) -> Iterator[Env]:
    application = Application()
    wikiroot = createNotesTree(tmp_path)
    page = TextPageFactory().create(wikiroot, "Страница 1", [])
    application.wikiroot = wikiroot

    env = Env(
        application=application,
        wikiroot=wikiroot,
        page=page,
        path=tmp_path,
    )

    def _on_page_update(sender, **kwargs) -> None:
        env.update_count += 1
        env.update_sender = sender

    application.onPageUpdate += _on_page_update

    yield env

    application.onPageUpdate -= _on_page_update
    application.wikiroot = None


def _change_alias(page: WikiPage, alias: str | None) -> None:
    page.alias = alias


def test_default(env: Env) -> None:
    assert env.page.alias is None
    assert env.page.title == "Страница 1"
    assert env.page.display_title == "Страница 1"


def test_alias_none(env: Env) -> None:
    env.page.alias = None
    assert env.page.alias is None
    assert env.page.title == "Страница 1"
    assert env.page.display_title == "Страница 1"


def test_alias_empty(env: Env) -> None:
    env.page.alias = ""
    assert env.page.alias is None
    assert env.page.title == "Страница 1"
    assert env.page.display_title == "Страница 1"


def test_alias_01(env: Env) -> None:
    assert env.update_count == 0
    assert env.update_sender is None

    env.page.alias = "Псевдоним"
    assert env.page.alias == "Псевдоним"
    assert env.page.title == "Страница 1"
    assert env.page.display_title == "Псевдоним"

    assert env.update_count == 1
    assert env.update_sender == env.page


def test_alias_02(env: Env) -> None:
    env.page.alias = "Псевдоним"
    newwiki = loadNotesTree(env.path)
    page = newwiki["Страница 1"]

    assert page.alias == "Псевдоним"
    assert page.title == "Страница 1"
    assert page.display_title == "Псевдоним"


def test_alias_03(env: Env) -> None:
    env.page.alias = "Псевдоним"
    env.application.wikiroot = None
    env.application.wikiroot = env.wikiroot

    newwiki = loadNotesTree(env.path)
    page = newwiki["Страница 1"]

    assert page.alias == "Псевдоним"
    assert page.title == "Страница 1"
    assert page.display_title == "Псевдоним"


def test_alias_04(env: Env) -> None:
    env.page.alias = "Псевдоним"
    env.page.save()
    env.application.wikiroot = None
    env.application.wikiroot = env.wikiroot

    newwiki = loadNotesTree(env.path)
    page = newwiki["Страница 1"]

    assert page.alias == "Псевдоним"
    assert page.title == "Страница 1"
    assert page.display_title == "Псевдоним"


def test_alias_readonly_01(env: Env) -> None:
    newwiki = loadNotesTree(env.path, readonly=True)
    page = newwiki["Страница 1"]

    with pytest.raises(ReadonlyException):
        _change_alias(page, "Тест")


def test_alias_readonly_02(env: Env) -> None:
    env.page.alias = "Псевдоним"

    newwiki = loadNotesTree(env.path, readonly=True)
    page = newwiki["Страница 1"]

    with pytest.raises(ReadonlyException):
        _change_alias(page, None)


def test_alias_readonly_03(env: Env) -> None:
    env.page.alias = "Псевдоним"

    newwiki = loadNotesTree(env.path, readonly=True)
    page = newwiki["Страница 1"]

    with pytest.raises(ReadonlyException):
        _change_alias(page, "")


def test_alias_readonly_04(env: Env) -> None:
    env.page.alias = "Псевдоним"

    newwiki = loadNotesTree(env.path, readonly=True)
    page = newwiki["Страница 1"]

    with pytest.raises(ReadonlyException):
        _change_alias(page, "test")


def test_display_title_rename_01(env: Env) -> None:
    env.page.display_title = None
    assert env.page.alias is None
    assert env.page.title == "Страница 1"
    assert env.page.display_title == "Страница 1"


def test_display_title_rename_02(env: Env) -> None:
    env.page.alias = "Псевдоним"
    env.page.display_title = None

    assert env.page.alias is None
    assert env.page.title == "Страница 1"
    assert env.page.display_title == "Страница 1"


def test_display_title_rename_03(env: Env) -> None:
    env.page.alias = "Псевдоним"
    env.page.display_title = ""

    assert env.page.alias is None
    assert env.page.title == "Страница 1"
    assert env.page.display_title == "Страница 1"


def test_display_title_rename_04(env: Env) -> None:
    env.page.alias = "Псевдоним"
    env.page.display_title = "Новый псевдоним"

    assert env.page.alias == "Новый псевдоним"
    assert env.page.title == "Страница 1"
    assert env.page.display_title == "Новый псевдоним"


def test_display_title_rename_05(env: Env) -> None:
    env.page.alias = None
    env.page.display_title = "Новый заголовок"

    assert env.page.alias is None
    assert env.page.title == "Новый заголовок"
    assert env.page.display_title == "Новый заголовок"


def test_alias_find_page_01(env: Env) -> None:
    subpage = TextPageFactory().create(env.page, "subpage", [])
    subpage.alias = "Подстраница"

    assert env.page["Подстраница"] is not None


def test_alias_find_page_02(env: Env) -> None:
    subpage_1 = TextPageFactory().create(env.page, "subpage_1", [])
    subpage_1.alias = "Подстраница 1"

    subpage_2 = TextPageFactory().create(subpage_1, "subpage_2", [])
    subpage_2.alias = "Подстраница 2"

    assert env.page["Подстраница 1/Подстраница 2"] is not None


def test_alias_find_page_03(env: Env) -> None:
    subpage_1 = TextPageFactory().create(env.page, "subpage_1", [])
    subpage_1.alias = "Подстраница 1"

    subpage_2 = TextPageFactory().create(subpage_1, "subpage_2", [])
    subpage_2.alias = "Подстраница 2"

    assert env.page["subpage_1/Подстраница 2"] is not None


def test_alias_find_page_04(env: Env) -> None:
    subpage_1 = TextPageFactory().create(env.page, "subpage_1", [])
    subpage_1.alias = "Подстраница 1"

    subpage_2 = TextPageFactory().create(subpage_1, "subpage_2", [])
    subpage_2.alias = "Подстраница 2"

    assert env.page["Подстраница 1/subpage_2"] is not None
