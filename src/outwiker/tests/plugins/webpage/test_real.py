"""Tests for downloading the web pages with the WebPage plugin.

The tests need a network connection and are skipped as too slow.
"""

import os.path
from pathlib import Path

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture
def download_params(tmp_path: Path) -> tuple[str, str]:
    """Directory for the downloaded site and the name of the static subdirectory."""
    return str(tmp_path), "__download"


@pytest.mark.skip(reason="Too slow")
def test_downloading_beautifulsoup(
    plugin_loader_gui: PluginsLoader, download_params: tuple[str, str]
) -> None:
    from webpage.downloader import DownloadController, Downloader

    temp_dir, static_dir_name = download_params
    controller = DownloadController(temp_dir, static_dir_name)
    downloader = Downloader()

    url = "http://www.crummy.com/software/BeautifulSoup/bs4/doc/"
    downloader.start(url, controller)

    assert downloader.success

    download_dir = os.path.join(temp_dir, static_dir_name)
    assert os.path.exists(download_dir)

    assert os.path.join(temp_dir, static_dir_name, "default.css")

    assert os.path.join(temp_dir, static_dir_name, "pygments.css")

    assert os.path.join(temp_dir, static_dir_name, "jquery.js")

    assert os.path.join(temp_dir, static_dir_name, "underscore.js")

    assert os.path.join(temp_dir, static_dir_name, "doctools.js")


@pytest.mark.skip(reason="Too slow")
def test_downloading_toster(
    plugin_loader_gui: PluginsLoader, download_params: tuple[str, str]
) -> None:
    from webpage.downloader import DownloadController, Downloader

    temp_dir, static_dir_name = download_params
    controller = DownloadController(temp_dir, static_dir_name)
    downloader = Downloader()

    url = "https://toster.ru/q/273244"
    downloader.start(url, controller)

    assert downloader.success


@pytest.mark.skip(reason="Too slow")
def test_downloading_stackoverflow_01(
    plugin_loader_gui: PluginsLoader, download_params: tuple[str, str]
) -> None:
    from webpage.downloader import DownloadController, Downloader

    temp_dir, static_dir_name = download_params
    controller = DownloadController(temp_dir, static_dir_name)
    downloader = Downloader()

    url = "http://ru.stackoverflow.com/questions/476918/django-%D0%97%D0%BD%D0%B0%D1%87%D0%B5%D0%BD%D0%B8%D0%B5-%D0%B2-%D0%B7%D0%B0%D0%B2%D0%B8%D1%81%D0%B8%D0%BC%D0%BE%D1%81%D1%82%D0%B8-%D0%BE%D1%82-%D0%B7%D0%BD%D0%B0%D1%87%D0%B5%D0%BD%D0%B8%D0%B9-%D0%B2-%D0%91%D0%94"
    downloader.start(url, controller)

    assert downloader.success


@pytest.mark.skip(reason="Too slow")
def test_downloading_stackoverflow_2(
    plugin_loader_gui: PluginsLoader, download_params: tuple[str, str]
) -> None:
    from webpage.downloader import DownloadController, Downloader

    temp_dir, static_dir_name = download_params
    controller = DownloadController(temp_dir, static_dir_name)
    downloader = Downloader()

    url = "https://ru.stackoverflow.com/questions/241337/Как-обработать-кириллические-символы-в-urllib-request-urlopen"
    downloader.start(url, controller)

    assert downloader.success
