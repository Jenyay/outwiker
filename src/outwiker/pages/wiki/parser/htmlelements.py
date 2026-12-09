

import outwiker.core.cssclasses as css
from outwiker.core.htmlformatter import HtmlFormatter


def create_link_to_page(href: str, text: str) -> str:
    html = HtmlFormatter()
    css_classes = [css.CSS_WIKI, css.CSS_LINK_PAGE]
    return html.link(href, text, css_classes)


def create_invalid_link_to_page(href: str, text: str) -> str:
    html = HtmlFormatter()
    css_classes = [css.CSS_WIKI, css.CSS_LINK_PAGE, css.CSS_LINK_PAGE_ERROR]
    return html.link(href, text, css_classes)


def create_link_to_attached_file(href: str, text: str) -> str:
    html = HtmlFormatter()
    css_classes = [css.CSS_WIKI, css.CSS_LINK_ATTACH, css.CSS_ATTACH_FILE]
    return html.link(href, text, css_classes)


def create_invalid_attached_file(filename: str) -> str:
    html = HtmlFormatter()
    css_classes = [css.CSS_WIKI, css.CSS_LINK_ATTACH, css.CSS_ATTACH_ERROR]
    return html.span(filename, css_classes)


def create_image(src: str, css_classes: list[str] | None = None) -> str:
    if css_classes:
        css_class = " ".join(css_classes)
        return f'<img class="{css_class}" src="{src}"/>'
    else:
        return f'<img src="{src}"/>'
