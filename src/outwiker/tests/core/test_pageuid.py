"""Tests for the PageUidDepot class."""

from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace

import pytest

from outwiker.api.core.tree import createNotesTree, generateLink
from outwiker.core.application import Application
from outwiker.core.exceptions import ReadonlyException
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def env(tmp_path: Path) -> Iterator[SimpleNamespace]:
    application = Application()
    wikiroot = createNotesTree(tmp_path)

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])

    page_1 = wikiroot["Страница 1"]
    application.wikiroot = None

    yield SimpleNamespace(application=application, wikiroot=wikiroot, page_1=page_1)

    application.wikiroot = None


def test_invalid_uid(env) -> None:
    assert env.wikiroot.getPageByUid("Абырвалг") is None


def test_empty_uid_not_generate(env) -> None:
    env.page_1._clearUid()
    uid = env.page_1.getUid(generate=False)
    assert uid is None


def test_empty_uid_generate(env) -> None:
    env.page_1._clearUid()
    uid = env.page_1.getUid(generate=True)
    assert uid is not None


def test_default_uid(env) -> None:
    uid = env.page_1.getUid(generate=False)
    assert uid is not None


def test_uid_not_changed(env) -> None:
    uid_1 = env.page_1.getUid(generate=False)
    uid_2 = env.page_1.getUid(generate=True)
    assert uid_1 == uid_2


def test_get_page_by_uid(env) -> None:
    uid = env.page_1.getUid(generate=False)
    assert env.wikiroot.getPageByUid(uid) is not None


def test_get_page_by_uid_deeper(env) -> None:
    factory = TextPageFactory()
    factory.create(env.wikiroot, "Страница 2", [])
    new_page = factory.create(env.wikiroot["Страница 2"], "Страница 3", [])

    uid = new_page.getUid(generate=False)
    assert env.wikiroot.getPageByUid(uid) is not None


def test_get_page_by_uid_upper(env) -> None:
    uid = env.page_1.getUid(generate=False)
    assert env.wikiroot.getPageByUid(uid.upper()) is not None


def test_change_uid(env) -> None:
    old_uid = env.page_1.getUid(generate=True)
    new_uid = "new_uid"
    env.page_1.setUid(new_uid)

    assert env.wikiroot.getPageByUid(new_uid).subpath == env.page_1.subpath
    assert env.wikiroot.getPageByUid(old_uid) is None


def test_change_uid_not_unique(env) -> None:
    factory = TextPageFactory()
    page_1_uid = env.page_1.getUid(generate=True)
    page_2 = factory.create(env.wikiroot, "Страница 2", [])

    with pytest.raises(KeyError):
        page_2.setUid(page_1_uid)


def test_change_uid_not_unique_upper(env) -> None:
    factory = TextPageFactory()
    page_1_uid = env.page_1.getUid(generate=True)
    page_2 = factory.create(env.wikiroot, "Страница 2", [])

    with pytest.raises(KeyError):
        page_2.setUid(page_1_uid.upper())


def test_change_uid_empty(env) -> None:
    factory = TextPageFactory()
    page_2 = factory.create(env.wikiroot, "Страница 2", [])

    with pytest.raises(ValueError):
        page_2.setUid("")


def test_change_uid_spaces(env) -> None:
    factory = TextPageFactory()
    page_2 = factory.create(env.wikiroot, "Страница 2", [])

    with pytest.raises(ValueError):
        page_2.setUid("    ")


def test_change_uid_slash(env) -> None:
    factory = TextPageFactory()
    page_2 = factory.create(env.wikiroot, "Страница 2", [])

    with pytest.raises(ValueError):
        page_2.setUid("1111/222")


def test_change_uid_none(env) -> None:
    factory = TextPageFactory()
    page_2 = factory.create(env.wikiroot, "Страница 2", [])

    with pytest.raises(ValueError):
        page_2.setUid(None)


def test_change_uid_readonly(env) -> None:
    new_uid = "new_uid"
    env.page_1.readonly = True

    with pytest.raises(ReadonlyException):
        env.page_1.setUid(new_uid)

    env.wikiroot.getPageByUid(new_uid)


def test_change_uid_equal(env) -> None:
    uid = env.page_1.getUid(generate=True)
    env.page_1.setUid(uid)

    assert env.wikiroot.getPageByUid(uid) is not None


def test_get_new_uid_readonly_generate_true(env) -> None:
    env.page_1._clearUid()
    env.page_1.readonly = True

    with pytest.raises(ReadonlyException):
        env.page_1.getUid(generate=True)


def test_get_new_uid_readonly_generate_false(env) -> None:
    env.page_1._clearUid()
    env.page_1.readonly = True

    uid = env.page_1.getUid(generate=False)
    assert uid is None


def test_get_new_uid_readonly_generate_default(env) -> None:
    env.page_1._clearUid()
    env.page_1.readonly = True

    uid = env.page_1.getUid()
    assert uid is None


def test_rename_page(env) -> None:
    uid = env.page_1.getUid()
    new_title = "Новый заголовок"
    env.page_1.title = new_title
    assert env.wikiroot.getPageByUid(uid).title == new_title


def test_remove_page(env) -> None:
    uid = env.page_1.getUid()
    assert env.wikiroot.getPageByUid(uid) is not None

    env.page_1.remove()
    assert env.wikiroot.getPageByUid(uid) is None


def test_move_page(env) -> None:
    uid = env.page_1.getUid()

    factory = TextPageFactory()
    factory.create(env.wikiroot, "Страница 2", [])
    new_page = factory.create(env.wikiroot["Страница 2"], "Страница 3", [])

    env.page_1.moveTo(new_page)
    assert env.wikiroot.getPageByUid(uid).subpath == env.page_1.subpath


def test_generate_link_01(env) -> None:
    env.application.wikiroot = env.wikiroot
    page = env.wikiroot["Страница 1"]
    uid = page.getUid()

    link = generateLink(env.application, page)
    assert "page://" in link
    assert uid in link


def test_generate_link_02(env) -> None:
    env.application.wikiroot = env.wikiroot
    page = env.wikiroot["Страница 1"]

    new_uid = "Абырвалг"
    page.setUid(new_uid)

    link = generateLink(env.application, page)
    assert "page://" in link
    assert "абырвалг" in link
