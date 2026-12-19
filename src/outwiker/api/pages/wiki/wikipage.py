import outwiker.pages.wiki.wikipage as _wikipage


def createWikiPage(
    parent,
    alias: str,
    tags: list[str],
    order_calculator=None,
):
    return _wikipage.WikiPageFactory().create(parent, alias, tags, order_calculator)
