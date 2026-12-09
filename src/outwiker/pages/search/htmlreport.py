
import html

from outwiker.core.utils import strftime_safe
from outwiker.gui.guiconfig import GeneralGuiConfig


class HtmlReport:
    """
    Класс для генерации HTML-а, для вывода найденных страниц
    """

    def __init__(self, pages, searchPhrase, searchTags, application):
        """
        pages - список найденных страниц
        searchPhrase - искомая фраза
        searchTags - теги, которые участвуют в поиске
        """
        self.__pages = pages
        self.__searchPhrase = searchPhrase
        self.__searchTags = searchTags
        self.__application = application

    def generate(self):
        """
        Сгенерить отчет
        """
        shell = """<html>
                <head>
                <meta http-equiv='Content-Type' content='text/html; charset=UTF-8'/>
                </head>
                <body>
                <ol type='1'>
                %s
                </ol>
                </body>
                </html>"""

        items = ""

        for page in self.__pages:
            items += self.generataPageView(page)

        result = shell % items
        return result

    def generataPageView(self, page):
        """
        Вернуть представление для одной страницы
        """
        item = f'<b><a href="page://{html.escape(page.subpath, True)}">{page.display_title}</a></b>'
        if page.parent.parent is not None:
            item += f" ({page.parent.display_title})"

        item += "<br>" + self.generatePageInfo(page) + "<p></p>"

        result = f"<li>{item}</li>\n"

        return result

    def generatePageInfo(self, page):
        tags = self.generatePageTags(page)
        date = self.generateDate(page)

        pageinfo = f"<font size='-1'>{tags}<br>{date}</font>"
        return pageinfo

    def generateDate(self, page):
        config = GeneralGuiConfig(self.__application.config)
        date_str = strftime_safe(page.datetime, config.dateTimeFormat.value)
        result = _("Last modified date: {0}").format(date_str)

        return result

    def generatePageTags(self, page):
        """
        Создать список тегов для страницы
        """
        result = _("Tags: ")
        for tag in page.tags:
            result += self.generageTagView(tag) + ", "

        result = result.removesuffix(", ")

        return result

    def generageTagView(self, tag):
        """
        Оформление для одного тега
        """
        if tag in self.__searchTags:
            style = "font-weight: bold; background-color: rgb(255,255,36);"
            return f"<span style='{style}'>{tag}</span>"
        else:
            return tag
