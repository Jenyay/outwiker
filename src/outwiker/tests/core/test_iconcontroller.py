"""Tests for the IconController class."""

import os
from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.defines import ICONS_EXTENSIONS, ICONS_STD_PREFIX, PAGE_ICON_NAME
from outwiker.core.exceptions import ReadonlyException
from outwiker.core.iconcontroller import IconController
from outwiker.tests.utils import createFile


class _StdIcons:
    """A temporary directory imitating the standard icons folder."""

    def __init__(self, path: str) -> None:
        self.path = path
        os.mkdir(self.path)
        self.subdir = os.path.join(path, "subdir")
        os.mkdir(self.subdir)

        self.icon_fname_png = ICONS_STD_PREFIX + "_example_icon_png.png"
        createFile(os.path.join(path, self.icon_fname_png))

        self.icon_fname_svg = ICONS_STD_PREFIX + "_example_icon_svg.svg"
        createFile(os.path.join(path, self.icon_fname_svg))

        createFile(os.path.join(self.subdir, self.icon_fname_png))


class _PageUpdateRecorder:
    """Counts the onPageUpdate events of the page under test."""

    def __init__(self) -> None:
        self.count = 0

    def on_page_update(self, page, change) -> None:
        self.count += 1


@pytest.fixture
def std_icons(tmp_path) -> _StdIcons:
    """Standard icons directory, fresh for each test."""
    return _StdIcons(str(tmp_path / "std_icons"))


@pytest.fixture
def recorder(single_text_page: WikiPage) -> Iterator[_PageUpdateRecorder]:
    """Recorder subscribed to the page update events."""
    recorder = _PageUpdateRecorder()
    single_text_page.root.onPageUpdate += recorder.on_page_update

    yield recorder

    single_text_page.root.onPageUpdate -= recorder.on_page_update


def test_display_name_01() -> None:
    fname = ""
    with pytest.raises(ValueError):
        IconController.display_name(fname)


def test_display_name_02() -> None:
    fname = None
    with pytest.raises(ValueError):
        IconController.display_name(fname)


def test_display_name_03() -> None:
    fname = "fname"
    display_name_right = "fname"

    result = IconController.display_name(fname)
    assert result == display_name_right


def test_display_name_04() -> None:
    fname = "fname.png"
    display_name_right = "fname"

    result = IconController.display_name(fname)
    assert result == display_name_right


def test_display_name_05() -> None:
    fname = "fname.jpeg"
    display_name_right = "fname"

    result = IconController.display_name(fname)
    assert result == display_name_right


def test_display_name_06() -> None:
    fname = "fname."
    display_name_right = "fname"

    result = IconController.display_name(fname)
    assert result == display_name_right


def test_display_name_07() -> None:
    fname = "fname.title.png"
    display_name_right = "fname.title"

    result = IconController.display_name(fname)
    assert result == display_name_right


def test_display_name_08() -> None:
    fname = ICONS_STD_PREFIX + "fname.png"
    display_name_right = "fname"

    result = IconController.display_name(fname)
    assert result == display_name_right


def test_is_builtin_invalid_fname_01() -> None:
    icons_path = "tmp"
    controller = IconController(icons_path)
    fname = ""

    with pytest.raises(ValueError):
        controller.is_builtin_icon(fname)


def test_is_builtin_invalid_fname_02() -> None:
    icons_path = "tmp"
    controller = IconController(icons_path)
    fname = None

    with pytest.raises(ValueError):
        controller.is_builtin_icon(fname)


def test_is_builtin_03(std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)
    fname = os.path.join(std_icons.path, ICONS_STD_PREFIX + "icon.png")

    assert controller.is_builtin_icon(fname)


def test_is_builtin_04(std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)
    fname = os.path.join(std_icons.path, "icon.png")

    assert not controller.is_builtin_icon(fname)


def test_is_builtin_08(std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)
    fname = os.path.join(std_icons.path, "qqq", ICONS_STD_PREFIX + "icon.png")

    assert controller.is_builtin_icon(fname)


def test_is_builtin_09(std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)
    fname = os.path.join(
        std_icons.path, "абыр", "абырвалг", ICONS_STD_PREFIX + "icon.png"
    )

    assert controller.is_builtin_icon(fname)


def test_get_icon_01(single_text_page: WikiPage) -> None:
    icons_path = "tmp"
    controller = IconController(icons_path)

    icon = controller.get_icon(single_text_page)
    assert icon is None


def test_get_icon_02(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = std_icons.icon_fname_png
    single_text_page.params.iconOption.value = icon_fname

    result = controller.get_icon(single_text_page)
    result_right = os.path.join(std_icons.path, icon_fname)

    assert result == result_right


def test_get_icon_invalid_builtin(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    controller = IconController(std_icons.path)

    icon_fname = "invalid.png"
    single_text_page.params.iconOption.value = icon_fname

    result = controller.get_icon(single_text_page)

    assert result is None


def test_get_icon_03(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = "subdir/" + std_icons.icon_fname_png
    single_text_page.params.iconOption.value = icon_fname

    result = controller.get_icon(single_text_page)
    result_right = os.path.join(std_icons.path, "subdir", std_icons.icon_fname_png)

    assert result == result_right


def test_get_icon_04(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = "subdir\\" + std_icons.icon_fname_png
    single_text_page.params.iconOption.value = icon_fname

    result = controller.get_icon(single_text_page)
    result_right = os.path.join(std_icons.path, "subdir", std_icons.icon_fname_png)

    assert result == result_right


def test_get_icon_png(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join(single_text_page.path, PAGE_ICON_NAME + ".png")
    createFile(icon_fname)

    result = controller.get_icon(single_text_page)
    result_right = icon_fname

    assert result == result_right


def test_get_icon_jpg(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join(single_text_page.path, PAGE_ICON_NAME + ".jpg")
    createFile(icon_fname)

    result = controller.get_icon(single_text_page)
    result_right = icon_fname

    assert result == result_right


def test_get_icon_jpeg(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join(single_text_page.path, PAGE_ICON_NAME + ".jpeg")
    createFile(icon_fname)

    result = controller.get_icon(single_text_page)
    result_right = icon_fname

    assert result == result_right


def test_get_icon_gif(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join(single_text_page.path, PAGE_ICON_NAME + ".gif")
    createFile(icon_fname)

    result = controller.get_icon(single_text_page)
    result_right = icon_fname

    assert result == result_right


def test_get_icon_bmp(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join(single_text_page.path, PAGE_ICON_NAME + ".bmp")
    createFile(icon_fname)

    result = controller.get_icon(single_text_page)
    result_right = icon_fname

    assert result == result_right


def test_get_icon_svg(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join(single_text_page.path, PAGE_ICON_NAME + ".svg")
    createFile(icon_fname)

    result = controller.get_icon(single_text_page)
    result_right = icon_fname

    assert result == result_right


def test_get_icon_invalid(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join(single_text_page.path, PAGE_ICON_NAME + ".xxx")
    createFile(icon_fname)

    result = controller.get_icon(single_text_page)
    result_right = None

    assert result == result_right


def test_get_icon_invalid_and_icon_in_options(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join(single_text_page.path, PAGE_ICON_NAME + ".xxx")
    createFile(icon_fname)

    single_text_page.params.iconOption.value = std_icons.icon_fname_png

    result = controller.get_icon(single_text_page)
    result_right = os.path.join(std_icons.path, std_icons.icon_fname_png)

    assert result == result_right


def test_get_icon_12(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join(single_text_page.path, PAGE_ICON_NAME + ".png")
    createFile(icon_fname)

    single_text_page.params.iconOption.value = "subdir\\example.png"

    result = controller.get_icon(single_text_page)
    result_right = icon_fname

    assert result == result_right


def test_get_icon_13(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join(single_text_page.path, PAGE_ICON_NAME + ".png")
    createFile(icon_fname)

    single_text_page.params.iconOption.value = "subdir/example.png"

    result = controller.get_icon(single_text_page)
    result_right = icon_fname

    assert result == result_right


def test_get_icon_redirect(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)
    redirected_icon = os.path.join(std_icons.subdir, "redirected.svg")
    createFile(redirected_icon)
    controller.add_redirect("example.png", os.path.join("subdir", "redirected.svg"))

    single_text_page.params.iconOption.value = "example.png"
    assert controller.get_icon(single_text_page) == os.path.join(
        std_icons.subdir, "redirected.svg"
    )


def test_get_icon_redirect_invalid(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    controller = IconController(std_icons.path)
    controller.add_redirect("example.png", os.path.join("subdir", "redirected.svg"))

    single_text_page.params.iconOption.value = "example.png"
    assert controller.get_icon(single_text_page) is None


def test_set_icon_builtin_01(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = ICONS_STD_PREFIX + "icon.png"
    icon_path = os.path.join(std_icons.path, icon_fname)

    controller.set_icon(single_text_page, icon_path)

    assert single_text_page.params.iconOption.value != ""
    assert icon_fname == single_text_page.params.iconOption.value


def test_set_icon_builtin_svg(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = ICONS_STD_PREFIX + "icon.svg"
    icon_path = os.path.join(std_icons.path, icon_fname)

    controller.set_icon(single_text_page, icon_path)

    assert single_text_page.params.iconOption.value != ""
    assert icon_fname == single_text_page.params.iconOption.value


def test_set_icon_builtin_02(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = ICONS_STD_PREFIX + "icon.png"
    icon_path = os.path.join(std_icons.path, icon_fname)
    icon_path = os.path.abspath(icon_path)

    controller.set_icon(single_text_page, icon_path)

    assert single_text_page.params.iconOption.value != ""
    assert icon_fname == single_text_page.params.iconOption.value


def test_set_icon_builtin_03(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join("подпапка", ICONS_STD_PREFIX + "icon.png")

    icon_path = os.path.join(std_icons.path, icon_fname)

    controller.set_icon(single_text_page, icon_path)

    assert single_text_page.params.iconOption.value != ""
    assert icon_fname == single_text_page.params.iconOption.value


def test_set_icon_builtin_04(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_fname = os.path.join("подпапка", ICONS_STD_PREFIX + "icon.png")

    icon_path = os.path.join(std_icons.path, icon_fname)
    icon_path = os.path.abspath(icon_path)

    controller.set_icon(single_text_page, icon_path)

    assert single_text_page.params.iconOption.value != ""
    assert icon_fname == single_text_page.params.iconOption.value


def test_svg_builtin_icons_01(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)
    icon_fname_png = ICONS_STD_PREFIX + "icon.png"
    icon_fname_svg = ICONS_STD_PREFIX + "icon.svg"

    icon_path_png = os.path.abspath(os.path.join(std_icons.path, icon_fname_png))
    icon_path_svg = os.path.abspath(os.path.join(std_icons.path, icon_fname_svg))

    createFile(icon_path_png)
    createFile(icon_path_svg)

    controller.set_icon(single_text_page, icon_path_png)
    received_icon = controller.get_icon(single_text_page)

    assert received_icon == icon_path_svg


def test_png_builtin_icons_01(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)
    icon_fname_png = ICONS_STD_PREFIX + "icon.png"

    icon_path_png = os.path.abspath(os.path.join(std_icons.path, icon_fname_png))

    createFile(icon_path_png)

    controller.set_icon(single_text_page, icon_path_png)
    received_icon = controller.get_icon(single_text_page)

    assert received_icon == icon_path_png


def test_set_icon_none_after_builtin(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    controller = IconController(std_icons.path)

    icon_fname = ICONS_STD_PREFIX + "icon.png"
    icon_path = os.path.join(std_icons.path, icon_fname)

    controller.set_icon(single_text_page, icon_path)
    controller.set_icon(single_text_page, None)

    assert single_text_page.icon is None


def test_set_icon_none_after_custom(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    controller = IconController(std_icons.path)

    icon_path = "testdata/images/icon.png"

    controller.set_icon(single_text_page, icon_path)
    controller.set_icon(single_text_page, None)

    assert single_text_page.icon is None


def test_set_icon_none_after_none(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    controller = IconController(std_icons.path)

    controller.set_icon(single_text_page, None)

    assert single_text_page.icon is None


def test_set_icon_builtin_event(
    single_text_page: WikiPage, std_icons: _StdIcons, recorder: _PageUpdateRecorder
) -> None:
    controller = IconController(std_icons.path)

    icon_fname = ICONS_STD_PREFIX + "icon.png"
    icon_path = os.path.join(std_icons.path, icon_fname)

    assert recorder.count == 0

    controller.set_icon(single_text_page, icon_path)
    assert recorder.count == 1

    controller.set_icon(single_text_page, icon_path)
    assert recorder.count == 2


def test_set_icon_custom_png(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_path = "testdata/images/icon.png"

    controller.set_icon(single_text_page, icon_path)

    assert os.path.exists(os.path.join(single_text_page.path, PAGE_ICON_NAME + ".png"))


def test_set_icon_custom_gif(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_path = "testdata/images/icon.gif"

    controller.set_icon(single_text_page, icon_path)

    assert os.path.exists(os.path.join(single_text_page.path, PAGE_ICON_NAME + ".gif"))


def test_set_icon_custom_bmp(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_path = "testdata/images/icon.bmp"

    controller.set_icon(single_text_page, icon_path)

    assert os.path.exists(os.path.join(single_text_page.path, PAGE_ICON_NAME + ".bmp"))


def test_set_icon_custom_jpg(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_path = "testdata/images/icon.jpg"

    controller.set_icon(single_text_page, icon_path)

    assert os.path.exists(os.path.join(single_text_page.path, PAGE_ICON_NAME + ".jpg"))


def test_set_icon_custom_jpeg(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_path = "testdata/images/icon.jpeg"

    controller.set_icon(single_text_page, icon_path)

    assert os.path.exists(os.path.join(single_text_page.path, PAGE_ICON_NAME + ".jpeg"))


def test_set_icon_custom_ico(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_path = "testdata/images/icon.ico"

    controller.set_icon(single_text_page, icon_path)

    assert os.path.exists(os.path.join(single_text_page.path, PAGE_ICON_NAME + ".ico"))


def test_set_icon_custom_svg(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    controller = IconController(std_icons.path)

    icon_path = "testdata/images/image1.svg"

    controller.set_icon(single_text_page, icon_path)

    assert os.path.exists(os.path.join(single_text_page.path, PAGE_ICON_NAME + ".svg"))


def test_set_icon_custom_remove_param(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    single_text_page.params.iconOption.value = "icon.png"

    controller = IconController(std_icons.path)

    icon_path = "testdata/images/icon.png"
    controller.set_icon(single_text_page, icon_path)

    assert single_text_page.params.iconOption.value == ""


def test_set_icon_custom_event(
    single_text_page: WikiPage, std_icons: _StdIcons, recorder: _PageUpdateRecorder
) -> None:
    single_text_page.params.iconOption.value = "icon.png"

    controller = IconController(std_icons.path)

    icon_path = "testdata/images/icon.png"

    assert recorder.count == 0

    controller.set_icon(single_text_page, icon_path)
    assert recorder.count == 1

    controller.set_icon(single_text_page, icon_path)
    assert recorder.count == 2


def test_set_icon_builtin_remove_files(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    # Create icon files in the page folder
    for extension in ICONS_EXTENSIONS:
        icon_fname = os.path.join(
            single_text_page.path, PAGE_ICON_NAME + "." + extension
        )
        createFile(icon_fname)

    controller = IconController(std_icons.path)

    icon_fname = os.path.join("подпапка", ICONS_STD_PREFIX + "icon.png")

    icon_path = os.path.join(std_icons.path, icon_fname)
    controller.set_icon(single_text_page, icon_path)

    # Checking custom icon files
    for extension in ICONS_EXTENSIONS:
        icon_fname = os.path.join(
            single_text_page.path, PAGE_ICON_NAME + "." + extension
        )
        assert not os.path.exists(icon_fname), icon_fname


def test_set_icon_invalid_extension_01(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    controller = IconController(std_icons.path)

    icon_fname = ICONS_STD_PREFIX + "icon.xxx"
    icon_path = os.path.join(std_icons.path, icon_fname)

    icon_path = os.path.abspath(icon_path)

    with pytest.raises(ValueError):
        controller.set_icon(single_text_page, icon_path)


def test_set_icon_invalid_extension_02(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    controller = IconController(std_icons.path)

    icon_path = "testdata/images/16x16.xxx"

    with pytest.raises(ValueError):
        controller.set_icon(single_text_page, icon_path)


def test_set_icon_custom_invalid_fname(
    single_text_page: WikiPage, std_icons: _StdIcons
) -> None:
    controller = IconController(std_icons.path)

    icon_path = "testdata/images/16x16_invalid.png"

    with pytest.raises(IOError):
        controller.set_icon(single_text_page, icon_path)


def test_set_icon_readonly(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    single_text_page.readonly = True

    controller = IconController(std_icons.path)

    icon_fname = ICONS_STD_PREFIX + "icon.png"
    icon_path = os.path.join(std_icons.path, icon_fname)

    icon_path = os.path.abspath(icon_path)

    with pytest.raises(ReadonlyException):
        controller.set_icon(single_text_page, icon_path)


def test_remove_icon_01(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    # Create icon files in the page folder
    for extension in ICONS_EXTENSIONS:
        icon_fname = os.path.join(
            single_text_page.path, PAGE_ICON_NAME + "." + extension
        )
        createFile(icon_fname)

    controller = IconController(std_icons.path)
    controller.remove_icon(single_text_page)

    # Checking custom icon files
    for extension in ICONS_EXTENSIONS:
        icon_fname = os.path.join(
            single_text_page.path, PAGE_ICON_NAME + "." + extension
        )
        assert not os.path.exists(icon_fname), icon_fname


def test_remove_icon_02(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    single_text_page.params.iconOption.value = "icon.png"

    controller = IconController(std_icons.path)
    controller.remove_icon(single_text_page)

    # Checking built-in icon
    assert single_text_page.params.iconOption.value == ""


def test_remove_icon_event(
    single_text_page: WikiPage, std_icons: _StdIcons, recorder: _PageUpdateRecorder
) -> None:
    single_text_page.params.iconOption.value = "icon.png"

    controller = IconController(std_icons.path)

    assert recorder.count == 0

    controller.remove_icon(single_text_page)
    assert recorder.count == 1

    controller.remove_icon(single_text_page)
    assert recorder.count == 2


def test_remove_icon_readonly(single_text_page: WikiPage, std_icons: _StdIcons) -> None:
    single_text_page.readonly = True

    controller = IconController(std_icons.path)

    with pytest.raises(ReadonlyException):
        controller.remove_icon(single_text_page)


def test_redirect(std_icons: _StdIcons) -> None:
    redirect_list = [
        ("__std_attach.png", os.path.join("office", "__std_clip.svg")),
        ("__std_calculator.png", os.path.join("office", "__std_calculator.png")),
        ("__std_cut.png", os.path.join("office", "__std_cut.png")),
        ("__std_cuter.png", os.path.join("office", "__std_cutter.png")),
        (
            "folders/__std_folder.svg",
            os.path.join("folders", "__std_folder_yellow.svg"),
        ),
        (
            "folders\\__std_folder.svg",
            os.path.join("folders", "__std_folder_yellow.svg"),
        ),
        (
            "folders/__std_folder.png",
            os.path.join("folders", "__std_folder_yellow.svg"),
        ),
        (
            "folders\\__std_folder.png",
            os.path.join("folders", "__std_folder_yellow.svg"),
        ),
        (
            "folders/__std_folder-black.svg",
            os.path.join("folders", "__std_folder_black.svg"),
        ),
        (
            "folders\\__std_folder-black.svg",
            os.path.join("folders", "__std_folder_black.svg"),
        ),
        (
            "folders/__std_folder-blue.svg",
            os.path.join("folders", "__std_folder_blue.svg"),
        ),
        (
            "folders\\__std_folder-blue.svg",
            os.path.join("folders", "__std_folder_blue.svg"),
        ),
        (
            "folders/__std_folder-green.svg",
            os.path.join("folders", "__std_folder_green.svg"),
        ),
        (
            "folders\\__std_folder-green.svg",
            os.path.join("folders", "__std_folder_green.svg"),
        ),
        (
            "folders/__std_folder-red.svg",
            os.path.join("folders", "__std_folder_red.svg"),
        ),
        (
            "folders\\__std_folder-red.svg",
            os.path.join("folders", "__std_folder_red.svg"),
        ),
        (
            "folders/__std_folder_open.svg",
            os.path.join("folders", "__std_folder-search.svg"),
        ),
        (
            "folders\\__std_folder_open.svg",
            os.path.join("folders", "__std_folder-search.svg"),
        ),
        (
            "folders/__std_folders.svg",
            os.path.join("folders", "__std_folders_yellow.svg"),
        ),
        (
            "folders\\__std_folders.svg",
            os.path.join("folders", "__std_folders_yellow.svg"),
        ),
        (
            "folders/__std_folder-vertical-document.png",
            os.path.join("folders", "__std_folder-vertical-document_yellow.svg"),
        ),
        (
            "folders\\__std_folder-vertical-document.png",
            os.path.join("folders", "__std_folder-vertical-document_yellow.svg"),
        ),
        (
            "folders/__std_folder-vertical-open.png",
            os.path.join("folders", "__std_folder-vertical-open_yellow.svg"),
        ),
        (
            "folders\\__std_folder-vertical-open.png",
            os.path.join("folders", "__std_folder-vertical-open_yellow.svg"),
        ),
        (
            "folders/__std_folder_clipboard.svg",
            os.path.join("folders", "__std_folder-clipboard.svg"),
        ),
        (
            "folders\\__std_folder_clipboard.svg",
            os.path.join("folders", "__std_folder-clipboard.svg"),
        ),
        (
            "__std_chart-bar.png",
            os.path.join("charts", "__std_chart-bar.svg"),
        ),
        (
            "__std_chart-line.png",
            os.path.join("charts", "__std_chart-line.svg"),
        ),
        (
            "__std_chart-pie.png",
            os.path.join("charts", "__std_chart-pie.svg"),
        ),
        (
            "__std_chart-organisation.png",
            os.path.join("charts", "__std_chart-organisation.svg"),
        ),
        (
            "__std_chart-down-color.png",
            os.path.join("charts", "__std_chart-arrow_down.svg"),
        ),
        (
            "__std_chart-up-color.png",
            os.path.join("charts", "__std_chart-arrow_up.svg"),
        ),
    ]

    controller = IconController(std_icons.path)
    for src, dst in redirect_list:
        assert dst == controller.take_redirect(src), src
