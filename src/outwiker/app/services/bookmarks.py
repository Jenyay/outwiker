

from outwiker.core.application import Application


def toggleBookmarkForCurrentPage(application: Application) -> bool | None:
    selected_page = application.selectedPage

    if selected_page is None:
        return None

    bookmarks = application.bookmarks

    if bookmarks.pageMarked(selected_page):
        bookmarks.remove(selected_page)
        return False
    else:
        bookmarks.add(selected_page)
        return True
