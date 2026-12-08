"""Tests for the registry of the notes tree."""

from typing import Any

from outwiker.api.core.tree import WikiDocument
from outwiker.core.registrynotestree import BaseSaver, NotesTreeRegistry
from outwiker.pages.text.textpage import TextPageFactory


class SimpleSaver(BaseSaver):
    """Saver that keeps the items in memory."""

    def __init__(self, items_dict: dict[str, Any]) -> None:
        self._items_dict = items_dict
        self.load_count = 0
        self.save_count = 0

    def load(self) -> dict[str, Any]:
        self.load_count += 1
        return self._items_dict

    def save(self, items_dict: dict[str, Any]) -> None:
        self.save_count += 1


def test_load() -> None:
    saver = SimpleSaver({})
    NotesTreeRegistry(saver)

    assert saver.load_count == 1
    assert saver.save_count == 0


def test_save() -> None:
    saver = SimpleSaver({})
    reg = NotesTreeRegistry(saver)
    reg.save()

    assert saver.save_count == 1


def test_get_section_or_create_01() -> None:
    saver = SimpleSaver({})
    reg = NotesTreeRegistry(saver)

    reg.get_section_or_create("раздел-1")
    reg.has_section("раздел-1")


def test_get_section_or_create_02() -> None:
    saver = SimpleSaver({})
    reg = NotesTreeRegistry(saver)

    reg.get_section_or_create("раздел-1", "раздел-2")
    reg.has_section("раздел-1", "раздел-2")


def test_get_section_or_create_03() -> None:
    saver = SimpleSaver(
        {
            "бла-бла-бла": 1000,
        }
    )
    reg = NotesTreeRegistry(saver)

    reg.get_section_or_create("бла-бла-бла")
    reg.has_section("бла-бла-бла")


def test_get_section_or_create_04() -> None:
    saver = SimpleSaver(
        {
            "раздел-1": {
                "бла-бла-бла": 1000,
            },
        }
    )
    reg = NotesTreeRegistry(saver)

    reg.get_section_or_create("раздел-1", "бла-бла-бла")
    reg.has_section("раздел-1", "бла-бла-бла")


def test_get_section_or_create_05() -> None:
    saver = SimpleSaver({})
    reg = NotesTreeRegistry(saver)

    subreg = reg.get_section_or_create("раздел-1", "раздел-2", "раздел-3")

    subreg.set("параметр", 100)
    assert reg.getint("раздел-1", "раздел-2", "раздел-3", "параметр") == 100


def test_get_section_or_create_06_invalid_type() -> None:
    saver = SimpleSaver(
        {
            "раздел-1": {
                "раздел-2": 0,
            }
        }
    )
    reg = NotesTreeRegistry(saver)

    subreg = reg.get_section_or_create("раздел-1", "раздел-2", "раздел-3")

    subreg.set("параметр", 100)
    assert reg.getint("раздел-1", "раздел-2", "раздел-3", "параметр") == 100


def test_registry_remove_page_01(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    wikiroot.registry.get_page_registry(page1)

    assert wikiroot.registry.has_section_for_page(page1)

    page1.remove()
    assert not wikiroot.registry.has_section_for_page(page1)


def test_registry_remove_page_02_subpage(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    page2 = factory.create(page1, "Страница 2", [])

    wikiroot.registry.get_page_registry(page2)
    assert wikiroot.registry.has_section_for_page(page2)

    page2.remove()
    assert not wikiroot.registry.has_section_for_page(page2)


def test_registry_remove_page_03_with_children(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    page2 = factory.create(page1, "Страница 2", [])

    wikiroot.registry.get_page_registry(page1)
    wikiroot.registry.get_page_registry(page2)
    assert wikiroot.registry.has_section_for_page(page1)
    assert wikiroot.registry.has_section_for_page(page2)

    page1.remove()
    assert not wikiroot.registry.has_section_for_page(page1)
    assert not wikiroot.registry.has_section_for_page(page2)


def test_registry_rename_page_01(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    reg = wikiroot.registry.get_page_registry(page1)
    reg.set("option", 1000)

    assert wikiroot.registry.has_section_for_page(page1)

    page1.title = "Бла-бла-бла"

    assert wikiroot.registry.has_section_for_page(page1)

    reg_new = wikiroot.registry.get_page_registry(page1)
    assert reg_new.getint("option") == 1000


def test_registry_rename_page_02_subpage(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    page2 = factory.create(page1, "Страница 2", [])
    reg = wikiroot.registry.get_page_registry(page2)
    reg.set("option", 1000)

    assert wikiroot.registry.has_section_for_page(page2)

    page2.title = "Бла-бла-бла"

    assert wikiroot.registry.has_section_for_page(page2)

    reg_new = wikiroot.registry.get_page_registry(page2)
    assert reg_new.getint("option") == 1000


def test_registry_rename_page_03_with_children(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    page2 = factory.create(page1, "Страница 20", [])
    reg = wikiroot.registry.get_page_registry(page2)
    reg.set("option", 1000)

    assert wikiroot.registry.has_section_for_page(page2)

    page1.title = "Бла-бла-бла"

    assert wikiroot.registry.has_section_for_page(page2)

    reg_new = wikiroot.registry.get_page_registry(page2)
    assert reg_new.getint("option") == 1000


def test_registry_move_page_01(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    page2 = factory.create(wikiroot, "Страница 200", [])
    reg = wikiroot.registry.get_page_registry(page1)
    reg.set("option", 1000)

    assert wikiroot.registry.has_section_for_page(page1)

    page1.moveTo(page2)

    assert wikiroot.registry.has_section_for_page(page1)

    reg_new = wikiroot.registry.get_page_registry(page1)
    assert reg_new.getint("option") == 1000


def test_registry_move_page_02(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    page2 = factory.create(wikiroot, "Страница 200", [])
    page3 = factory.create(page1, "Страница", [])

    reg = wikiroot.registry.get_page_registry(page3)
    reg.set("option", 1000)

    assert wikiroot.registry.has_section_for_page(page3)

    page3.moveTo(page2)

    assert wikiroot.registry.has_section_for_page(page3)

    reg_new = wikiroot.registry.get_page_registry(page3)
    assert reg_new.getint("option") == 1000


def test_registry_move_page_03(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    page2 = factory.create(page1, "Страница 200", [])
    page3 = factory.create(page2, "Страница", [])

    reg = wikiroot.registry.get_page_registry(page3)
    reg.set("option", 1000)

    assert wikiroot.registry.has_section_for_page(page3)

    page3.moveTo(page1)

    assert wikiroot.registry.has_section_for_page(page3)

    reg_new = wikiroot.registry.get_page_registry(page3)
    assert reg_new.getint("option") == 1000


def test_registry_move_page_04(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    page2 = factory.create(page1, "Страница 200", [])
    page3 = factory.create(page2, "Страница", [])

    reg = wikiroot.registry.get_page_registry(page3)
    reg.set("option", 1000)

    assert wikiroot.registry.has_section_for_page(page3)

    page3.moveTo(wikiroot)

    assert wikiroot.registry.has_section_for_page(page3)

    reg_new = wikiroot.registry.get_page_registry(page3)
    assert reg_new.getint("option") == 1000


def test_registry_move_page_05(wikiroot: WikiDocument) -> None:
    factory = TextPageFactory()
    page1 = factory.create(wikiroot, "Страница 1", [])
    page2 = factory.create(page1, "Страница 200", [])
    page3 = factory.create(wikiroot, "Страница", [])

    reg = wikiroot.registry.get_page_registry(page3)
    reg.set("option", 1000)

    assert wikiroot.registry.has_section_for_page(page3)

    page3.moveTo(page2)

    assert wikiroot.registry.has_section_for_page(page3)

    reg_new = wikiroot.registry.get_page_registry(page3)
    assert reg_new.getint("option") == 1000
