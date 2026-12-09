"""Tests for the export of the wiki pages to HTML (the Export2Html plugin)."""

from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from outwiker.api.core.tree import WikiDocument, loadNotesTree
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.core.defines import PAGE_RESULT_HTML
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.utilites.textfile import readTextFile


@pytest.fixture(scope="module")
def ow_application(ow_application_factory) -> OutWikerApplication:
    """Main window with the actions GUI, the plugin adds its items to the menu."""
    return ow_application_factory(enableActionsGui=True)


@pytest.fixture
def wikiroot_with_pages(
    application: Application,
    plugin_loader_gui: PluginsLoader,
    wiki_copy: Callable[[str], Path],
) -> Iterator[WikiDocument]:
    """
    Sample wiki with the pages used by the tests, opened in the application.

    The application with the main window is shared between the tests of the
    module, so the wiki is opened before the test and closed after it.
    The wiki is copied to a temporary directory, so the application saving
    the wiki state does not modify the original data in testdata.
    """
    wikiroot = loadNotesTree(wiki_copy("testdata/samplewiki"))
    application.wikiroot = wikiroot

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def exporter_factory(plugin_loader_gui: PluginsLoader) -> Any:
    """
    Factory of the exporters.

    The plugin modules are importable only after the plugin loading, that is
    why they are imported in the fixtures rather than at the module level.
    """
    from export2html.exporterfactory import ExporterFactory

    return ExporterFactory


@pytest.fixture
def long_name_generator(plugin_loader_gui: PluginsLoader) -> Any:
    """Name generator including the titles of the parent pages into the names."""
    from export2html.longnamegenerator import LongNameGenerator

    return LongNameGenerator


@pytest.fixture
def title_name_generator(plugin_loader_gui: PluginsLoader) -> Any:
    """Name generator using only the title of the page."""
    from export2html.titlenamegenerator import TitleNameGenerator

    return TitleNameGenerator


@pytest.fixture
def plugin_exceptions(plugin_loader_gui: PluginsLoader) -> Any:
    """Errors raised by the plugin."""
    from export2html import exceptions

    return exceptions


@pytest.fixture
def export_branch(
    application: Application, plugin_loader_gui: PluginsLoader
) -> Callable[[Any, Any, Path], list[str]]:
    """
    Factory exporting the branch of the wiki starting from the given page.

    Returns the list of the errors occurred during the export.
    """
    from export2html.branchexporter import BranchExporter

    def _export(start_page, name_generator, outdir: Path) -> list[str]:
        exporter = BranchExporter(start_page, name_generator, application)
        return exporter.export(outdir=outdir, imagesonly=False, alwaysOverwrite=False)

    return _export


def _export_page(exporter, outdir: Path, exportname: str, imagesonly: bool) -> None:
    """Export the page to the directory without overwriting existing files."""
    exporter.export(
        outdir=outdir,
        exportname=exportname,
        imagesonly=imagesonly,
        alwaysOverwrite=False,
    )


def _read_exported_page(outdir: Path, exportname: str) -> str:
    """Read the content of the exported page."""
    return readTextFile(outdir / (exportname + ".html"))


def test_loading(plugin_loader_gui: PluginsLoader) -> None:
    """The only plugin from the plugin directory is loaded."""
    assert len(plugin_loader_gui) == 1
    assert plugin_loader_gui["Export2Html"] is not None


def test_exporter_page(exporter_factory, wikiroot_with_pages: WikiDocument) -> None:
    """The exporter is created for the page passed to the factory."""
    page = wikiroot_with_pages["Страница 1"]

    exporter = exporter_factory.getExporter(page)

    assert exporter.page == page


def test_export_single_page(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The exported page gets an HTML file and a directory with its content."""
    page_name = "Страница 1"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=False)

    assert (tmp_path / (page_name + ".html")).is_file()
    assert (tmp_path / page_name).is_dir()
    assert (tmp_path / page_name / "__icon.png").exists()

    assert not (tmp_path / "__index.html").exists()
    assert not (tmp_path / PAGE_RESULT_HTML).exists()


def test_export_with_name(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The name of the file and the directory can differ from the page title."""
    page_name = "Страница 1"
    export_name = "Бла-бла-бла"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[page_name])
    _export_page(exporter, tmp_path, export_name, imagesonly=False)

    assert (tmp_path / (export_name + ".html")).is_file()
    assert (tmp_path / export_name).is_dir()
    assert (tmp_path / export_name / "__icon.png").exists()


def test_attaches_single_page(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The attachments of the page are copied to the export directory."""
    page_name = "Страница 1"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=False)

    for attach_name in (
        "__init__.py",
        "source.py",
        "add.png",
        "memorial.gif",
        "wall.gif",
        "image.tif",
    ):
        assert (tmp_path / page_name / attach_name).exists()


def test_attaches_images_single_page(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """Only the images are copied from the attachments."""
    page_name = "Страница 1"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=True)

    assert not (tmp_path / page_name / "__init__.py").exists()
    assert not (tmp_path / page_name / "source.py").exists()

    for attach_name in ("add.png", "memorial.gif", "wall.gif", "image.tif"):
        assert (tmp_path / page_name / attach_name).exists()


def test_link_to_files_html(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The links to the attached files are changed on the exported HTML page."""
    page_name = "Страница 1"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=True)

    text = _read_exported_page(tmp_path, page_name)

    assert f'<img src="{page_name}/add.png">' in text
    assert f'<img alt="Картинка" src="{page_name}/add.png" border="1">' in text
    assert f'<a href="{page_name}/wall1.gif">ссылка на файл</a>.' in text
    assert (
        f'<a title="Это title" href="{page_name}/wall1.gif">ссылка на файл</a>.' in text
    )
    assert (
        f'<a href="{page_name}/wall1.gif" title="Это title">ссылка на файл</a>.' in text
    )
    assert "А этот __attach/ содержится в тексте" in text

    assert '<img src="__attach/add.png">' not in text


def test_link_to_files_html_with_name(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The links are changed to the directory named after the export name."""
    page_name = "Страница 1"
    export_name = "Бла-бла-бла"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[page_name])
    _export_page(exporter, tmp_path, export_name, imagesonly=True)

    text = _read_exported_page(tmp_path, export_name)

    assert f'<img src="{export_name}/add.png">' in text
    assert f'<a href="{export_name}/wall1.gif">ссылка на файл</a>.' in text
    assert "А этот __attach/ содержится в тексте" in text


def test_link_to_files_wiki(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The links to the attached files are changed on the exported wiki page."""
    full_page_name = "Типы страниц/wiki-страница"
    page_name = "wiki-страница"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[full_page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=True)

    text = _read_exported_page(tmp_path, page_name)

    assert f'<img src="{page_name}/add.png"/>' in text
    assert f'<a href="{page_name}/wall1.gif">ссылка на файл</a>' in text
    assert "А этот __attach/ содержится в тексте" in text
    assert (
        f'<a href="{page_name}/image.jpg">'
        f'<img src="{page_name}/__thumb/th_maxsize_250_image.jpg"/></a>' in text
    )


def test_link_to_files_wiki_with_name(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The links are changed to the directory named after the export name."""
    full_page_name = "Типы страниц/wiki-страница"
    export_name = "Бла-бла-бла"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[full_page_name])
    _export_page(exporter, tmp_path, export_name, imagesonly=True)

    text = _read_exported_page(tmp_path, export_name)

    assert f'<img src="{export_name}/add.png"/>' in text
    assert f'<a href="{export_name}/wall1.gif">ссылка на файл</a>' in text
    assert "А этот __attach/ содержится в тексте" in text
    assert (
        f'<a href="{export_name}/image.jpg">'
        f'<img src="{export_name}/__thumb/th_maxsize_250_image.jpg"/></a>' in text
    )


def test_wiki_page_thumb(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The directory with the thumbnails is copied."""
    full_page_name = "Типы страниц/wiki-страница"
    page_name = "wiki-страница"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[full_page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=True)

    assert (tmp_path / page_name / "image.jpg").exists()
    assert (tmp_path / page_name / "__thumb").exists()


def test_files_export_text_page(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The text page is exported like the other page types."""
    full_page_name = "Типы страниц/Текстовая страница"
    page_name = "Текстовая страница"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[full_page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=False)

    assert (tmp_path / (page_name + ".html")).is_file()
    assert (tmp_path / page_name).is_dir()


def test_attaches_export_text_page(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The attachments of the text page are copied to the export directory."""
    full_page_name = "Типы страниц/Текстовая страница"
    page_name = "Текстовая страница"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[full_page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=False)

    for attach_name in (
        "__init__.py",
        "source.py",
        "anchor.png",
        "application.png",
        "box.png",
    ):
        assert (tmp_path / page_name / attach_name).exists()


def test_html_from_text_page(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The content of the text page is escaped while creating the HTML."""
    full_page_name = "Типы страниц/Текстовая страница"
    page_name = "Текстовая страница"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[full_page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=True)

    text = _read_exported_page(tmp_path, page_name)

    assert "&lt;a href=&quot;http://jenyay.net&quot;&gt;bla-bla-bla&lt;/a&gt;" in text


def test_text_template(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """The HTML file of the text page is created from the template."""
    full_page_name = "Типы страниц/Текстовая страница"
    page_name = "Текстовая страница"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[full_page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=True)

    text = _read_exported_page(tmp_path, page_name)

    assert "<head>" in text
    assert "</head>" in text
    assert "<body>" in text
    assert "</body>" in text
    assert "<pre>" in text
    assert "</pre>" in text
    assert f"<title>{page_name}</title>" in text


def test_attaches_images_export_text_page(
    exporter_factory, wikiroot_with_pages: WikiDocument, tmp_path: Path
) -> None:
    """Only the images are copied from the attachments of the text page."""
    full_page_name = "Типы страниц/Текстовая страница"
    page_name = "Текстовая страница"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[full_page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=True)

    assert not (tmp_path / page_name / "__init__.py").exists()
    assert not (tmp_path / page_name / "source.py").exists()

    for attach_name in ("anchor.png", "application.png", "box.png"):
        assert (tmp_path / page_name / attach_name).exists()


def test_file_exists(
    exporter_factory,
    plugin_exceptions,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The existing file is protected from overwriting until it is allowed."""
    page_name = "Страница 1"

    exporter = exporter_factory.getExporter(wikiroot_with_pages[page_name])
    _export_page(exporter, tmp_path, page_name, imagesonly=False)

    with pytest.raises(plugin_exceptions.FileAlreadyExists):
        _export_page(exporter, tmp_path, page_name, imagesonly=False)

    exporter.export(
        outdir=tmp_path,
        exportname=page_name,
        imagesonly=False,
        alwaysOverwrite=True,
    )


def test_invalid_format(
    exporter_factory, plugin_exceptions, wikiroot_with_pages: WikiDocument
) -> None:
    """The page type that cannot be saved as HTML is not exported."""
    page = wikiroot_with_pages["Типы страниц/Страница поиска"]

    with pytest.raises(plugin_exceptions.InvalidPageFormat):
        exporter_factory.getExporter(page)


def test_export_branch_files(
    export_branch,
    long_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The branch export creates the files and the directories of all pages."""
    page = wikiroot_with_pages["Страница 1"]

    result = export_branch(page, long_name_generator(page), tmp_path)

    assert len(result) == 0, result

    page_name = "Страница 1"
    assert (tmp_path / page_name).exists()
    assert (tmp_path / (page_name + ".html")).exists()
    assert (tmp_path / page_name / "__icon.png").exists()

    child_name = page_name + "_Страница 2"
    assert (tmp_path / child_name).exists()
    assert (tmp_path / (child_name + ".html")).exists()
    assert (tmp_path / child_name / "__icon.gif").exists()

    subchild_name = child_name + "_Страница 5"
    assert (tmp_path / subchild_name).exists()
    assert (tmp_path / (subchild_name + ".html")).exists()
    assert (tmp_path / subchild_name / "__icon.gif").exists()

    other_child_name = child_name + "_Страница 6"
    assert (tmp_path / other_child_name).exists()
    assert (tmp_path / (other_child_name + ".html")).exists()
    assert (tmp_path / other_child_name / "__icon.png").exists()

    grandchild_name = other_child_name + "_Страница 7"
    assert (tmp_path / grandchild_name).exists()
    assert (tmp_path / (grandchild_name + ".html")).exists()
    assert (tmp_path / grandchild_name / "__icon.png").exists()

    assert (tmp_path / "__index.html").is_file()
    assert (tmp_path / PAGE_RESULT_HTML).is_file()


def test_export_branch_root(
    export_branch,
    long_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The export starting from the root of the wiki."""
    result = export_branch(
        wikiroot_with_pages, long_name_generator(wikiroot_with_pages), tmp_path
    )

    assert len(result) == 3, result

    wiki_name = "samplewiki"

    page_name = wiki_name + "_Страница 1"
    assert (tmp_path / page_name).exists()
    assert (tmp_path / (page_name + ".html")).exists()

    child_name = page_name + "_Страница 2"
    assert (tmp_path / child_name).exists()
    assert (tmp_path / (child_name + ".html")).exists()

    subchild_name = child_name + "_Страница 5"
    assert (tmp_path / subchild_name).exists()
    assert (tmp_path / (subchild_name + ".html")).exists()

    other_child_name = child_name + "_Страница 6"
    assert (tmp_path / other_child_name).exists()
    assert (tmp_path / (other_child_name + ".html")).exists()

    grandchild_name = other_child_name + "_Страница 7"
    assert (tmp_path / grandchild_name).exists()
    assert (tmp_path / (grandchild_name + ".html")).exists()


def test_export_branch_files_title_names(
    export_branch,
    title_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The branch export with the short names taken from the page titles."""
    page = wikiroot_with_pages["Страница 1"]

    result = export_branch(page, title_name_generator(tmp_path), tmp_path)

    assert len(result) == 0, result

    for page_name in (
        "Страница 1",
        "Страница 2",
        "Страница 2 (1)",
        "Страница 2 (2)",
        "Страница 5",
        "Страница 6",
        "Страница 7",
    ):
        assert (tmp_path / page_name).exists()
        assert (tmp_path / (page_name + ".html")).exists()

    assert (tmp_path / "__index.html").is_file()
    assert (tmp_path / PAGE_RESULT_HTML).is_file()


def test_branch_content_title_names_1(
    export_branch,
    title_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The links to the attached files are changed in the branch export."""
    page = wikiroot_with_pages["Страница 1"]

    export_branch(page, title_name_generator(tmp_path), tmp_path)

    text = _read_exported_page(tmp_path, "Страница 2 (1)")

    assert '<img src="Страница 2 (1)/cake.png"/>' in text
    assert '<a href="Страница 2 (1)/calendar.png">calendar.png</a>' in text


def test_branch_content_title_names_2(
    export_branch,
    title_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The links to the attached files are changed in the branch export."""
    page = wikiroot_with_pages["Страница 1"]

    export_branch(page, title_name_generator(tmp_path), tmp_path)

    text = _read_exported_page(tmp_path, "Страница 2 (2)")

    assert '<img src="Страница 2 (2)/cd.png"/>' in text
    assert '<a href="Страница 2 (2)/cd_go.png">cd_go.png</a>' in text


def test_link_to_pages_html_long_names(
    export_branch,
    long_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The links to the pages are corrected in the branch export."""
    page = wikiroot_with_pages["Страница 1"]

    export_branch(page, long_name_generator(page), tmp_path)

    text = _read_exported_page(tmp_path, "Страница 1_Страница 2_Страница 6")

    assert '<A HREF="/Типы страниц">/Типы страниц</A>' in text

    assert (
        '<A HREF="Страница 1_Страница 2_Страница 6_Страница 7_Страница 2.html">'
        "/Страница 1/Страница 2/Страница 6/Страница 7/Страница 2</A>" in text
    )

    assert (
        '<A HREF="Страница 1_Страница 2_Страница 6_Страница 7_Страница 2.html">'
        "Страница 7/Страница 2</A>" in text
    )

    assert (
        '<A HREF="Страница 1_Страница 2_Страница 6_Страница 7_Страница 2.html">'
        "Еще одна ссылка</A>" in text
    )

    assert (
        '<A HREF="Страница 1_Страница 2_Страница 6_Страница 7.html">Страница 7</A>'
        in text
    )

    assert (
        '<A HREF="Страница 1_Страница 2_Страница 6_Страница 7_Страница 2.html" '
        'title="бла-бла-бла">'
        "Ссылка на /Страница 1/Страница 2/Страница 6/Страница 7/Страница 2</A>" in text
    )

    assert (
        '<A HREF="Страница 1_Страница 2_Страница 6_Страница 7.html" '
        'title="бла-бла-бла">Ссылка на Страницу 7</A>' in text
    )


def test_link_to_pages_html_title_names(
    export_branch,
    title_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The links to the pages are corrected in the branch export."""
    page = wikiroot_with_pages["Страница 1"]

    export_branch(page, title_name_generator(tmp_path), tmp_path)

    text = _read_exported_page(tmp_path, "Страница 6")

    assert '<A HREF="/Типы страниц">/Типы страниц</A>' in text

    assert (
        '<A HREF="Страница 2 (2).html">'
        "/Страница 1/Страница 2/Страница 6/Страница 7/Страница 2</A>" in text
    )

    assert '<A HREF="Страница 2 (2).html">Страница 7/Страница 2</A>' in text
    assert '<A HREF="Страница 2 (2).html">Еще одна ссылка</A>' in text
    assert '<A HREF="Страница 7.html">Страница 7</A>' in text

    assert (
        '<A HREF="Страница 2 (2).html" title="бла-бла-бла">'
        "Ссылка на /Страница 1/Страница 2/Страница 6/Страница 7/Страница 2</A>" in text
    )

    assert (
        '<A HREF="Страница 7.html" title="бла-бла-бла">Ссылка на Страницу 7</A>' in text
    )


def test_link_to_page_by_proticol_long_names(
    export_branch,
    long_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The links like page://... are replaced in the branch export."""
    export_branch(
        wikiroot_with_pages, long_name_generator(wikiroot_with_pages), tmp_path
    )

    text = _read_exported_page(tmp_path, "samplewiki_Страница 1")

    assert (
        '<a href="samplewiki_Страница 1_Страница 2_Страница 6_Страница 7_Страница 2.html">'
        in text
    )


def test_link_to_page_by_proticol_title_names_01(
    export_branch,
    title_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The links like page://... are replaced in the branch export."""
    export_branch(wikiroot_with_pages, title_name_generator(tmp_path), tmp_path)

    text = _read_exported_page(tmp_path, "Страница 1")

    assert '<a href="Страница 2 (2).html">' in text


def test_link_to_page_by_proticol_title_names_02(
    export_branch,
    title_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The links like page://... are replaced in the branch export."""
    export_branch(wikiroot_with_pages, title_name_generator(tmp_path), tmp_path)

    text = _read_exported_page(tmp_path, "Страница 2 (2)")

    assert '<a href="Страница 2 (1).html">' in text


def test_link_to_page_by_proticol_title_names_03(
    export_branch,
    title_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The links like page://... are replaced in the branch export."""
    export_branch(wikiroot_with_pages, title_name_generator(tmp_path), tmp_path)

    text = _read_exported_page(tmp_path, "Страница 2 (2)")

    assert '<a href="Страница 3.html">' in text


def test_link_to_anchor_by_proticol_title_names_01(
    export_branch,
    title_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The links like page://... with an anchor are replaced too."""
    export_branch(wikiroot_with_pages, title_name_generator(tmp_path), tmp_path)

    text = _read_exported_page(tmp_path, "Страница 2 (2)")

    assert '<a href="Страница 7.html#anchor">' in text


def test_relative_link_title_names_01(
    export_branch,
    title_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The relative links to the pages are replaced in the branch export."""
    export_branch(wikiroot_with_pages, title_name_generator(tmp_path), tmp_path)

    text = _read_exported_page(tmp_path, "Страница 2 (2)")

    assert '<a href="Страница 2 (1).html">' in text


def test_relative_link_title_names_02(
    export_branch,
    title_name_generator,
    wikiroot_with_pages: WikiDocument,
    tmp_path: Path,
) -> None:
    """The relative links to the pages are replaced in the branch export."""
    export_branch(wikiroot_with_pages, title_name_generator(tmp_path), tmp_path)

    text = _read_exported_page(tmp_path, "Страница 2 (2)")

    assert '<a href="Страница 7.html">' in text
