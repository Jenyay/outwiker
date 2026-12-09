

import outwiker.core.cssclasses as css


class HtmlFormatter:
    def __init__(self, classes: list[str] | None = None):
        self._error_template = '<div class="{classes}">{content}</div>'
        self._image_template = '<img class="{classes}" src="{content}" />'
        self._block_template = '<div class="{classes}">{content}</div>'
        self._span_template = '<span class="{classes}">{content}</span>'

        self._error_classes: list[str] = [css.CSS_ERROR]
        self._image_classes: list[str] = [css.CSS_IMAGE]
        self._block_classes: list[str] = []
        self._span_classes: list[str] = []

        self._common_classes = classes if classes is not None else []

    def _format(self, content: str, template: str, css_classes: list[str]) -> str:
        classes = " ".join(self._common_classes + css_classes)
        return template.format(classes=classes, content=content)

    def error(self, content: str, css_classes: list[str] | None = None) -> str:
        if css_classes is None:
            css_classes = []

        return self._format(
            content, self._error_template, self._error_classes + css_classes
        )

    def image(self, content: str, css_classes: list[str] | None = None) -> str:
        if css_classes is None:
            css_classes = []

        return self._format(
            content, self._image_template, self._image_classes + css_classes
        )

    def block(self, content: str, other_classes: list[str] | None = None) -> str:
        if other_classes is None:
            other_classes = []

        return self._format(
            content, self._block_template, self._block_classes + other_classes
        )

    def span(self, content: str, other_classes: list[str] | None = None) -> str:
        if other_classes is None:
            other_classes = []

        return self._format(
            content, self._span_template, self._span_classes + other_classes
        )

    def link(
        self, href: str, text: str, css_classes: list[str] | None = None
    ) -> str:
        if css_classes:
            css_class = " ".join(css_classes)
            return f'<a class="{css_class}" href="{href}">{text}</a>'
        else:
            return f'<a href="{href}">{text}</a>'

    def anchor(self, anchor: str) -> str:
        return f'<a id="{anchor}"></a>'
