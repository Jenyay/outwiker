"""Tests for the local search of a phrase in the text."""

from outwiker.gui.controls.searchreplacepanelcontroller import LocalSearcher


def test_1() -> None:
    text = "1111 sdf sdf 111 657 111 1111 sdf sdf1243"
    phrase = "111"

    searcher = LocalSearcher()
    searcher.search(text, phrase)

    assert len(searcher.result) == 4

    assert searcher.result[0].position == 0
    assert searcher.result[0].phrase == phrase

    assert searcher.result[1].position == 13
    assert searcher.result[1].phrase == phrase

    assert searcher.result[2].position == 21
    assert searcher.result[2].phrase == phrase

    assert searcher.result[3].position == 25
    assert searcher.result[3].phrase == phrase


def test_2() -> None:
    text = "1111 sdf sdf 111 657 111 1111 sdf sdf1243"
    phrase = "222"

    searcher = LocalSearcher()
    searcher.search(text, phrase)

    assert len(searcher.result) == 0


def test_3() -> None:
    text = "бЛабл sdf sdf Бла 657 бла блА sdf sdf1243"
    phrase = "бЛа"

    searcher = LocalSearcher()
    searcher.search(text, phrase)

    assert len(searcher.result) == 4

    assert searcher.result[0].position == 0
    assert searcher.result[0].phrase.lower() == phrase.lower()

    assert searcher.result[1].position == 14
    assert searcher.result[1].phrase.lower() == phrase.lower()

    assert searcher.result[2].position == 22
    assert searcher.result[2].phrase.lower() == phrase.lower()

    assert searcher.result[3].position == 26
    assert searcher.result[3].phrase.lower() == phrase.lower()


def test_4() -> None:
    text = "111 бла-Бла-блА"
    phrase = "бЛа-"

    searcher = LocalSearcher()
    searcher.search(text, phrase)

    assert len(searcher.result) == 2

    assert searcher.result[0].position == 4
    assert searcher.result[0].phrase.lower() == phrase.lower()

    assert searcher.result[1].position == 8
    assert searcher.result[1].phrase.lower() == phrase.lower()
