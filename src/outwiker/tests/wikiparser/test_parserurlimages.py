"""Tests for the images parsing by the URL of the wiki parser."""

import pytest

from outwiker.pages.wiki.parser.wikiparser import Parser


@pytest.mark.parametrize(
    "url",
    [
        "http://jenyay.net/social/feed.png",
        "http://jenyay.net/social/image.webp",
        "http://jenyay.net/social/feed.jpg",
        "http://jenyay.net/social/feed.jpeg",
        "http://jenyay.net/social/feed.bmp",
        "http://jenyay.net/social/feed.tif",
        "http://jenyay.net/social/feed.tiff",
        "http://jenyay.net/social/feed.gif",
        "http://www.wuala.com/jenyayIlin/Photos/%D0%A1%D0%BC%D0%BE%D0%BB%D0%B5%D0%BD%D1%81%D0%BA.%20%D0%96%D0%B8%D0%B2%D0%BE%D1%82%D0%BD%D1%8B%D0%B5/smolensk_animals_01.jpg",
        "https://lh5.googleusercontent.com/-IbkA63YQYq0/Ub4Axyf2sNI/AAAAAAAADiY/q8fRG3uXtRY/s700/2013-06-16+09.06.29.jpg",
        "https://lh5.googleusercontent.com/-_StTTaVjYXw/Ub4A0Gz7VaI/AAAAAAAADik/2BP9muKXDWQ/s700/2013-06-16+13.27.27.jpg",
        "https://lh4.googleusercontent.com/-0r9yj2bE02A/UbQcriTO4oI/AAAAAAAADfM/bQAHRmcqr6Y/w617-h822-no/2013-06-08_19-28-28_430.jpg",
    ],
)
def test_url_image_by_url(wiki_parser: Parser, url: str) -> None:
    text = f"бла-бла-бла \n{url} бла-бла-бла\nбла-бла-бла"
    result = (
        f'бла-бла-бла \n<img class="ow-image" src="{url}"/> бла-бла-бла\nбла-бла-бла'
    )

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)
