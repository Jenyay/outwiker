"""Tests for the TableOfContents plugin parser."""

from outwiker.core.pluginsloader import PluginsLoader


def test_plugin_load(plugin_loader: PluginsLoader) -> None:
    """The only plugin from the directory is loaded."""
    assert len(plugin_loader) == 1


def test_parser_01(plugin_loader: PluginsLoader) -> None:
    """Empty text produces no sections."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = ""

    contents = parser.parse(text)

    assert contents == []


def test_parser_02(plugin_loader: PluginsLoader) -> None:
    """A heading line with leading spaces is not parsed."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """  !! Абырвалг"""

    contents = parser.parse(text)

    assert contents == []


def test_parser_03(plugin_loader: PluginsLoader) -> None:
    """A simple heading is parsed."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """!! Абырвалг"""

    contents = parser.parse(text)

    assert len(contents) == 1
    assert contents[0].title == "Абырвалг"
    assert contents[0].level == 1
    assert contents[0].anchor == ""


def test_parser_04(plugin_loader: PluginsLoader) -> None:
    """Spaces around the heading title are removed."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """!!    Абырвалг    """

    contents = parser.parse(text)

    assert len(contents) == 1
    assert contents[0].title == "Абырвалг"
    assert contents[0].level == 1
    assert contents[0].anchor == ""


def test_parser_05(plugin_loader: PluginsLoader) -> None:
    """The title with several words is parsed."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """!! Абырвалг 123"""

    contents = parser.parse(text)

    assert len(contents) == 1
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""


def test_parser_06(plugin_loader: PluginsLoader) -> None:
    """A line break inside the title is removed."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """!! Абырвалг\\
 123"""

    contents = parser.parse(text)

    assert len(contents) == 1
    assert contents[0].title == """Абырвалг 123"""
    assert contents[0].level == 1
    assert contents[0].anchor == ""


def test_parser_07(plugin_loader: PluginsLoader) -> None:
    """Headings of different levels are parsed."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """!! Абырвалг 123
!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_08(plugin_loader: PluginsLoader) -> None:
    """Headings separated by an empty line are parsed."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """!! Абырвалг 123

!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_09(plugin_loader: PluginsLoader) -> None:
    """Headings among the other text are parsed."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! Абырвалг 123

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_10(plugin_loader: PluginsLoader) -> None:
    """Headings inside [= ... =] blocks are ignored."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! Абырвалг 123

[=
!! Это не заголовок
=]

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_11(plugin_loader: PluginsLoader) -> None:
    """Headings inside a multi-line [= ... =] block are ignored."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! Абырвалг 123

[=
dsfasdf
!! Это не заголовок

asdf
=]

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_12(plugin_loader: PluginsLoader) -> None:
    """Three headings are parsed."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! Абырвалг 123

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234

фывафыва

!!!! Еще один заголовок

фывафыва
"""

    contents = parser.parse(text)

    assert len(contents) == 3


def test_parser_13(plugin_loader: PluginsLoader) -> None:
    """Anchors in the heading line are extracted."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! [[#якорь1]]Абырвалг 123

ывапыва ывп выап
выапывп ываап ывап

!!! [[#якорь2]] Абырвалг 234

фывафыва

!!!! Еще один заголовок

фывафыва
"""

    contents = parser.parse(text)

    assert len(contents) == 3
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == "якорь1"

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == "якорь2"


def test_parser_14(plugin_loader: PluginsLoader) -> None:
    """Anchors with spaces inside are extracted."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! [[# якорь1  ]]Абырвалг 123

ывапыва ывп выап
выапывп ываап ывап

!!! [[#  якорь2   ]] Абырвалг 234

фывафыва

!!!! Еще один заголовок

фывафыва
"""

    contents = parser.parse(text)

    assert len(contents) == 3
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == "якорь1"

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == "якорь2"


def test_parser_15(plugin_loader: PluginsLoader) -> None:
    """Anchors on the line before the heading are extracted."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

[[#якорь1]]
!! Абырвалг 123

ывапыва ывп выап
выапывп ываап ывап

[[#якорь2]]
!!! Абырвалг 234

фывафыва

!!!! Еще один заголовок

фывафыва
"""

    contents = parser.parse(text)

    assert len(contents) == 3
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == "якорь1"

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == "якорь2"


def test_parser_16(plugin_loader: PluginsLoader) -> None:
    """Anchors at the end of the heading line are extracted."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! Абырвалг 123 [[#якорь1]]

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234 [[#якорь2]]

фывафыва

!!!! Еще один заголовок

фывафыва
"""

    contents = parser.parse(text)

    assert len(contents) == 3
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == "якорь1"

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == "якорь2"


def test_parser_17(plugin_loader: PluginsLoader) -> None:
    """Markup in the title is kept."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! Абырвалг [=123=] [[#якорь1]]

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234 [[#якорь2]]

фывафыва

!!!! Еще один заголовок

фывафыва
"""

    contents = parser.parse(text)

    assert len(contents) == 3
    assert contents[0].title == "Абырвалг [=123=]"
    assert contents[0].level == 1
    assert contents[0].anchor == "якорь1"

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == "якорь2"


def test_parser_18(plugin_loader: PluginsLoader) -> None:
    """Headings inside an indented [= ... =] block are ignored."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! Абырвалг 123

   [=
dsfasdf
!! Это не заголовок

asdf
   =]

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_19(plugin_loader: PluginsLoader) -> None:
    """Headings inside a [= ... =] block with leading text are ignored."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! Абырвалг 123

wdsdaf [=
dsfasdf
!! Это не заголовок

asdf
asdfasdf   =]

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_20(plugin_loader: PluginsLoader) -> None:
    """A one-line [= ... =] block is ignored and the headings are parsed."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

[= asfsaf fasdg=]

!! Абырвалг 123

wdsdaf [=
dsfasdf
!! Это не заголовок

asdf
asdfasdf   =]

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_21(plugin_loader: PluginsLoader) -> None:
    """An unclosed [= ... =] block does not hide the headings."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

[= asfsaf fasdg

!! Абырвалг 123

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_22(plugin_loader: PluginsLoader) -> None:
    """A stray closing bracket does not hide the headings."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

 asfsaf fasdg

!! Абырвалг 123

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234

=]"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_23(plugin_loader: PluginsLoader) -> None:
    """A stray closing bracket before the headings does not hide them."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

=]
 asfsaf fasdg

!! Абырвалг 123

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234

=]"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_24(plugin_loader: PluginsLoader) -> None:
    """Anchors on the line before the heading and in the heading are extracted."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

[[#якорь1_2]]
!! [[#якорь1_1]] Абырвалг 123

ывапыва ывп выап
выапывп ываап ывап

[[#якорь2_2]]
!!! Абырвалг 234 [[#якорь2_3]]

фывафыва

!!!! Еще один заголовок

фывафыва
"""

    contents = parser.parse(text)

    assert len(contents) == 3
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == "якорь1_1"

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == "якорь2_2"


def test_parser_25(plugin_loader: PluginsLoader) -> None:
    """Headings inside [@ ... @] blocks are ignored."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

!! Абырвалг 123

[@
!! Это не заголовок
@]

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""


def test_parser_26(plugin_loader: PluginsLoader) -> None:
    """Headings inside nested [= ... =] and [@ ... @] blocks are ignored."""
    from tableofcontents.contentsparser import ContentsParser

    parser = ContentsParser()

    text = """ывп ыфвп ваы

[=
!! Это не заголовок
=]

!! Абырвалг 123

[=
[@
!! Это не заголовок
@]
=]

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234"""

    contents = parser.parse(text)

    assert len(contents) == 2
    assert contents[0].title == "Абырвалг 123"
    assert contents[0].level == 1
    assert contents[0].anchor == ""

    assert contents[1].title == "Абырвалг 234"
    assert contents[1].level == 2
    assert contents[1].anchor == ""
