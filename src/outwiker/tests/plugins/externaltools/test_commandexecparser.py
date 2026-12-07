"""Tests for the parser of the commands of the External Tools plugin."""

import os.path

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.defines import PAGE_RESULT_HTML
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory


@pytest.fixture
def parser(
    application: Application,
    plugin_loader: PluginsLoader,
    single_wiki_page: WikiPage,
) -> Parser:
    """Wiki parser with the commands added by the External Tools plugin."""
    return ParserFactory().make(single_wiki_page, application)


@pytest.fixture
def command_exec_parser(plugin_loader: PluginsLoader):
    """Parser of the commands of the External Tools plugin."""
    from externaltools.commandexec.commandexecparser import CommandExecParser

    return CommandExecParser


@pytest.fixture
def page_text_path(single_wiki_page: WikiPage) -> str:
    """Path to the source text of the test page."""
    return os.path.join(single_wiki_page.path, "__page.text")


@pytest.fixture
def page_html_path(single_wiki_page: WikiPage) -> str:
    """Path to the result HTML file of the test page."""
    return os.path.join(single_wiki_page.path, PAGE_RESULT_HTML)


@pytest.fixture
def page_attach_path(single_wiki_page: WikiPage) -> str:
    """Path to the attachments directory of the test page."""
    return Attachment(single_wiki_page).getAttachPath(False)


def test_plugin_load(plugin_loader: PluginsLoader):
    assert len(plugin_loader) == 1


def test_empty(parser: Parser):
    text = "(:exec:)(:execend:)"
    validResult = ""

    result = parser.toHtml(text)
    assert result == validResult


def test_command_exec_parser_01_empty(command_exec_parser, single_wiki_page: WikiPage):
    text = ""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 0


def test_command_exec_parser_02(command_exec_parser, single_wiki_page: WikiPage):
    text = "gvim"

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert len(result[0].params) == 0


def test_command_exec_parser_03(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim
krusader"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 2

    assert result[0].command == "gvim"
    assert len(result[0].params) == 0

    assert result[1].command == "krusader"
    assert len(result[1].params) == 0


def test_command_exec_parser_04(command_exec_parser, single_wiki_page: WikiPage):
    text = """

    gvim


      krusader

"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 2

    assert result[0].command == "gvim"
    assert len(result[0].params) == 0

    assert result[1].command == "krusader"
    assert len(result[1].params) == 0


def test_command_exec_parser_05_params(command_exec_parser, single_wiki_page: WikiPage):
    text = "gvim -d файл1.txt файл2.txt"

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["-d", "файл1.txt", "файл2.txt"]


def test_command_exec_parser_06_params(command_exec_parser, single_wiki_page: WikiPage):
    text = "  gvim   -d   файл1.txt   файл2.txt   "

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["-d", "файл1.txt", "файл2.txt"]


def test_command_exec_parser_07_params(command_exec_parser, single_wiki_page: WikiPage):
    text = '  gvim   -d   "Имя файла 1.txt"   "Имя файла 2.txt"   '

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["-d", "Имя файла 1.txt", "Имя файла 2.txt"]


def test_command_exec_parser_08_params(command_exec_parser, single_wiki_page: WikiPage):
    text = r'  gvim   -d   "Имя файла 1\".txt"   "Имя файла 2.txt"   '

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["-d", 'Имя файла 1".txt', "Имя файла 2.txt"]


def test_command_exec_parser_09_params(command_exec_parser, single_wiki_page: WikiPage):
    text = """
        gvim   -d   "Имя файла 1.txt"   "Имя файла 2.txt"


        krusader Параметр1 "Параметр 2 с пробелом"

        """

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 2

    assert result[0].command == "gvim"
    assert result[0].params == ["-d", "Имя файла 1.txt", "Имя файла 2.txt"]

    assert result[1].command == "krusader"
    assert result[1].params == ["Параметр1", "Параметр 2 с пробелом"]


def test_command_exec_parser_10_join(command_exec_parser, single_wiki_page: WikiPage):
    text = r"""gvim \
"Имя файла"
"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1

    assert result[0].command == "gvim"
    assert result[0].params == ["Имя файла"]


def test_command_exec_parser_11_join(command_exec_parser, single_wiki_page: WikiPage):
    text = r"""gvim \
   "Имя файла"
"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1

    assert result[0].command == "gvim"
    assert result[0].params == ["Имя файла"]


def test_command_exec_parser_join_01(command_exec_parser, single_wiki_page: WikiPage):
    text = r"""gvim \


"Имя файла"
"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1

    assert result[0].command == "gvim"
    assert result[0].params == ["Имя файла"]


def test_command_exec_parser_13_invalid(
    command_exec_parser, single_wiki_page: WikiPage
):
    text = r"""gvim \ asdfadsf"""

    parser = command_exec_parser(single_wiki_page)
    parser.parse(text)


def test_command_exec_parser_14_params(command_exec_parser, single_wiki_page: WikiPage):
    text = "gvim -d"

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["-d"]


def test_command_exec_parser_15_params(command_exec_parser, single_wiki_page: WikiPage):
    text = 'gvim "c:\\temp\\abyrvalg\\rrr\\nnn"'

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["c:\\temp\\abyrvalg\\rrr\\nnn"]


def test_macros_page_01(
    command_exec_parser,
    single_wiki_page: WikiPage,
    page_text_path: str,
):
    text = """gvim %page%"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == [page_text_path]


def test_macros_page_02(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim %PAGE%"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["%PAGE%"]


def test_macros_page_03(
    command_exec_parser,
    single_wiki_page: WikiPage,
    page_text_path: str,
):
    text = """gvim \\
%page%"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == [page_text_path]


def test_macros_html_01(
    command_exec_parser,
    single_wiki_page: WikiPage,
    page_html_path: str,
):
    text = """gvim %html%"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == [page_html_path]


def test_macros_folder_01(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim %folder%"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == [single_wiki_page.path]


def test_macros_folder_02(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim %folder%/111.txt"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == [single_wiki_page.path + "/111.txt"]


def test_macros_folder_03(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim %FOLDER%"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["%FOLDER%"]


def test_macros_attach_01(
    command_exec_parser,
    single_wiki_page: WikiPage,
    page_attach_path: str,
):
    text = """gvim %attach%"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == [page_attach_path]


def test_macros_attach_02(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim %ATTACH%"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["%ATTACH%"]


def test_macros_attach_03(
    command_exec_parser,
    single_wiki_page: WikiPage,
    page_attach_path: str,
):
    text = """gvim Attach:абырвалг.txt"""

    attachPath = os.path.join(page_attach_path, "абырвалг.txt")

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == [attachPath]


def test_macros_attach_04(
    command_exec_parser,
    single_wiki_page: WikiPage,
    page_attach_path: str,
):
    text = '''gvim "Attach:абырвалг главрыба.txt"'''

    attachPath = os.path.join(page_attach_path, "абырвалг главрыба.txt")

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == [attachPath]


def test_macros_attach_05(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim xAttach:абырвалг.txt"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["xAttach:абырвалг.txt"]


def test_macros_attach_06(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim attach:абырвалг.txt"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["attach:абырвалг.txt"]


def test_macros_app_01(command_exec_parser, single_wiki_page: WikiPage):
    text = """%folder%/gvim"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == single_wiki_page.path + "/gvim"


def test_macros_app_02(
    command_exec_parser,
    single_wiki_page: WikiPage,
    page_attach_path: str,
):
    text = """%attach%/gvim"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == page_attach_path + "/gvim"


def test_comments_01(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim fname
# Комментарий"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["fname"]


def test_comments_02(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim fname

# Комментарий


"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["fname"]


def test_comments_03(command_exec_parser, single_wiki_page: WikiPage):
    text = """# Комментарий

gvim fname"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["fname"]


def test_comments_04(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim fname # Комментарий"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["fname", "#", "Комментарий"]


def test_comments_05(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim fname
#Комментарий"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["fname"]


def test_comments_06(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim fname \\
#Комментарий"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["fname"]


def test_comments_07(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim \\
#Комментарий
fname"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["fname"]


def test_comments_08(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim \\
 #Комментарий"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["#Комментарий"]


def test_comments_09(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim \\
 #Комментарий

"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 1
    assert result[0].command == "gvim"
    assert result[0].params == ["#Комментарий"]


def test_comments_10(command_exec_parser, single_wiki_page: WikiPage):
    text = """gvim
# Комментарий
krusader
# Комментарий 2
"""

    parser = command_exec_parser(single_wiki_page)
    result = parser.parse(text)

    assert len(result) == 2

    assert result[0].command == "gvim"
    assert result[0].params == []

    assert result[1].command == "krusader"
    assert result[1].params == []
