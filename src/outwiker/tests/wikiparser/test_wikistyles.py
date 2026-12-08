"""Tests for the block and inline styles of the wiki notation."""

import re

from outwiker.api.core.tree import WikiPage
from outwiker.core.attachment import Attachment
from outwiker.pages.wiki.parser.tokenwikistyle import StyleGenerator
from outwiker.pages.wiki.parser.wikiparser import Parser


def test_block_01(wiki_parser: Parser) -> None:
    text = """текст
%class-red%
бла-бла-бла
%%
"""
    result = """текст
<div class="class-red">бла-бла-бла</div>"""
    assert result == wiki_parser.toHtml(text)


def test_block_02(wiki_parser: Parser) -> None:
    text = """текст
%_class-red%
бла-бла-бла
%%
"""
    result = """текст
<div class="_class-red">бла-бла-бла</div>"""
    assert result == wiki_parser.toHtml(text)


def test_invalid_01_space(wiki_parser: Parser) -> None:
    text = """текст
% class-red%
бла-бла-бла
%%
"""
    result = text
    assert result == wiki_parser.toHtml(text)


def test_invalid_02_name(wiki_parser: Parser) -> None:
    text = """текст
%1class-red%
бла-бла-бла
%%
"""
    result = text
    assert result == wiki_parser.toHtml(text)


def test_invalid_03_name(wiki_parser: Parser) -> None:
    text = """текст
%абырвалг-class-red%
бла-бла-бла
%%
"""
    result = text
    assert result == wiki_parser.toHtml(text)


def test_invalid_04_space_begin(wiki_parser: Parser) -> None:
    text = """текст
 %class-red%
бла-бла-бла
%%
"""
    result = text
    assert result == wiki_parser.toHtml(text)


def test_invalid_05_space_end(wiki_parser: Parser) -> None:
    text = """текст
%class-red%
бла-бла-бла
 %%
"""
    result = text
    assert result == wiki_parser.toHtml(text)


def test_block_standard(wiki_parser: Parser) -> None:
    text = """текст
%red%
бла-бла-бла
%%
"""
    result = """текст
<div style="color: red;">бла-бла-бла</div>"""
    assert result == wiki_parser.toHtml(text)


def test_block_space_begin_right(wiki_parser: Parser) -> None:
    text = """текст
%red%  
бла-бла-бла
%%
"""
    result = """текст
<div style="color: red;">бла-бла-бла</div>"""
    assert result == wiki_parser.toHtml(text)


def test_block_space_end_right(wiki_parser: Parser) -> None:
    text = """текст
%red%
бла-бла-бла
%%   
текст
"""
    result = """текст
<div style="color: red;">бла-бла-бла</div>текст
"""
    assert result == wiki_parser.toHtml(text)


def test_block_space(wiki_parser: Parser) -> None:
    text = """текст
%red%    
бла-бла-бла
%%   
текст
"""
    result = """текст
<div style="color: red;">бла-бла-бла</div>текст
"""
    assert result == wiki_parser.toHtml(text)


def test_noparse_01(wiki_parser: Parser) -> None:
    text = """текст
%class-red%
бла-бла-бла
[=%%=]
"""
    result = """текст
%class-red%
бла-бла-бла
%%
"""
    assert result == wiki_parser.toHtml(text)


def test_with_thumbnails_before(
    single_wiki_page: WikiPage, wiki_parser: Parser
) -> None:
    Attachment(single_wiki_page).attach(["testdata/images/icon.png"])
    text = """текст %thumb width=32%Attach:icon.png%%
%class-red%
бла-бла-бла
%%
"""
    expected_regex = """текст <a href="__attach/icon\\.png"><img src="__attach/__thumb/th_width_32_icon\\.png\\?rnd=\\d+"/></a>
<div class="class-red">бла-бла-бла</div>"""

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_with_thumbnails_after(single_wiki_page: WikiPage, wiki_parser: Parser) -> None:
    Attachment(single_wiki_page).attach(["testdata/images/icon.png"])
    text = """текст
%class-red%
бла-бла-бла
%%
%thumb width=32%Attach:icon.png%%"""
    expected_regex = """текст
<div class="class-red">бла-бла-бла</div><a href="__attach/icon\\.png"><img src="__attach/__thumb/th_width_32_icon\\.png\\?rnd=\\d+"/></a>"""

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_with_thumbnails_inside(
    single_wiki_page: WikiPage, wiki_parser: Parser
) -> None:
    Attachment(single_wiki_page).attach(["testdata/images/icon.png"])
    text = """текст
%class-red%
бла-бла-бла %thumb width=32%Attach:icon.png%%
%%"""
    expected_regex = """текст
<div class="class-red">бла-бла-бла <a href="__attach/icon\\.png"><img src="__attach/__thumb/th_width_32_icon\\.png\\?rnd=\\d+"/></a></div>"""

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_with_thumbnails_between(
    single_wiki_page: WikiPage, wiki_parser: Parser
) -> None:
    Attachment(single_wiki_page).attach(["testdata/images/icon.png"])
    text = """текст
%class-red%
бла-бла-бла
%%

%thumb width=32%Attach:icon.png%%

%class-red%
бла-бла-бла
%%"""
    expected_regex = """текст
<div class="class-red">бла-бла-бла</div>
<a href="__attach/icon\\.png"><img src="__attach/__thumb/th_width_32_icon\\.png\\?rnd=\\d+"/></a>

<div class="class-red">бла-бла-бла</div>"""
    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_style_01(wiki_parser: Parser) -> None:
    text = "текст %class-red%бла-бла-бла%% текст"
    result = 'текст <span class="class-red">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_style_02(wiki_parser: Parser) -> None:
    text = "текст %_class-red%бла-бла-бла%% текст"
    result = 'текст <span class="_class-red">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_style_space_01(wiki_parser: Parser) -> None:
    text = "текст %class-red% бла-бла-бла %% текст"
    result = 'текст <span class="class-red"> бла-бла-бла </span> текст'

    assert result == wiki_parser.toHtml(text)


def test_style_nested_01(wiki_parser: Parser) -> None:
    text = "текст %class-red%бла_class-red %class-blue%бла_class-blue%% бла%% текст"
    result = 'текст <span class="class-red">бла_class-red <span class="class-blue">бла_class-blue</span> бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_style_nested_01_space(wiki_parser: Parser) -> None:
    text = "текст %class-red% бла_class-red %class-blue% бла_class-blue %% бла %% текст"
    result = 'текст <span class="class-red"> бла_class-red <span class="class-blue"> бла_class-blue </span> бла </span> текст'

    assert result == wiki_parser.toHtml(text)


def test_style_nested_02(wiki_parser: Parser) -> None:
    text = "текст %class-red%%class-blue%бла_class-blue%%%% текст"
    result = 'текст <span class="class-red"><span class="class-blue">бла_class-blue</span></span> текст'

    assert result == wiki_parser.toHtml(text)


def test_style_nested_02_space(wiki_parser: Parser) -> None:
    text = "текст %class-red% %class-blue% бла_class-blue %% %% текст"
    result = 'текст <span class="class-red"> <span class="class-blue"> бла_class-blue </span> </span> текст'

    assert result == wiki_parser.toHtml(text)


def test_style_nested_03(wiki_parser: Parser) -> None:
    text = "текст %class-red%бла_class-red %class-blue%бла_class-blue%% %class-yellow%бла_class-yellow%% бла-бла %% текст"
    result_valid = 'текст <span class="class-red">бла_class-red <span class="class-blue">бла_class-blue</span> <span class="class-yellow">бла_class-yellow</span> бла-бла </span> текст'
    result = wiki_parser.toHtml(text)

    assert result_valid == result, result


def test_style_nested_skip_01(wiki_parser: Parser) -> None:
    text = "текст %class-red%абыр валг [=%%=] проверка%% текст"
    result_valid = 'текст <span class="class-red">абыр валг %% проверка</span> текст'
    result = wiki_parser.toHtml(text)

    assert result_valid == result, result


def test_style_nested_skip_02(wiki_parser: Parser) -> None:
    text = "текст %class-red%абырвалг %class-blue%текст class-blue%% [=%%=] проверка%% текст"
    result_valid = 'текст <span class="class-red">абырвалг <span class="class-blue">текст class-blue</span> %% проверка</span> текст'
    result = wiki_parser.toHtml(text)

    assert result_valid == result, result


def test_style_nested_skip_03(wiki_parser: Parser) -> None:
    text = "текст %class-red%абырвалг %class-blue%текст class-blue%% 111 [=%%=] проверка%% текст"
    result_valid = 'текст <span class="class-red">абырвалг <span class="class-blue">текст class-blue</span> 111 %% проверка</span> текст'
    result = wiki_parser.toHtml(text)

    assert result_valid == result, result


def test_style_nested_skip_04(wiki_parser: Parser) -> None:
    text = "текст %class-red%абырвалг [=%%=] %class-blue%текст class-blue%% проверка%% текст"
    result_valid = 'текст <span class="class-red">абырвалг %% <span class="class-blue">текст class-blue</span> проверка</span> текст'
    result = wiki_parser.toHtml(text)

    assert result_valid == result, result


def test_style_nested_skip_05(wiki_parser: Parser) -> None:
    text = "текст %class-red%абырвалг %class-yellow%текст class-yellow%% [=%%=] %class-blue%текст class-blue%% проверка%% текст"
    result_valid = 'текст <span class="class-red">абырвалг <span class="class-yellow">текст class-yellow</span> %% <span class="class-blue">текст class-blue</span> проверка</span> текст'
    result = wiki_parser.toHtml(text)

    assert result_valid == result, result


def test_many_styles_01(wiki_parser: Parser) -> None:
    text = "текст %class-red class-my%бла-бла-бла%% текст"
    result = 'текст <span class="class-red class-my">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_many_styles_02(wiki_parser: Parser) -> None:
    text = "текст %class-my class-red%бла-бла-бла%% текст"
    result = 'текст <span class="class-my class-red">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_red_color(wiki_parser: Parser) -> None:
    text = "текст %red%бла-бла-бла%% текст"
    result = 'текст <span style="color: red;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_red_color_upper(wiki_parser: Parser) -> None:
    text = "текст %RED%бла-бла-бла%% текст"
    result = 'текст <span style="color: red;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_red_color_param_upper(wiki_parser: Parser) -> None:
    text = "текст %color=RED%бла-бла-бла%% текст"
    result = 'текст <span style="color: RED;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_red_color_param(wiki_parser: Parser) -> None:
    text = "текст %color=red%бла-бла-бла%% текст"
    result = 'текст <span style="color: red;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_red_color_param_quote_single(wiki_parser: Parser) -> None:
    text = "текст %color='red'%бла-бла-бла%% текст"
    result = 'текст <span style="color: red;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_red_color_param_quote_double(wiki_parser: Parser) -> None:
    text = 'текст %color="red"%бла-бла-бла%% текст'
    result = 'текст <span style="color: red;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_color_value_01(wiki_parser: Parser) -> None:
    text = 'текст %color="#11AA55"%бла-бла-бла%% текст'
    result = 'текст <span style="color: #11AA55;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_color_value_02(wiki_parser: Parser) -> None:
    text = 'текст %color="#11AA55"%бла-бла-бла%% текст %color="#22BB66"%бла-бла-бла%%'
    result = 'текст <span style="color: #11AA55;">бла-бла-бла</span> текст <span style="color: #22BB66;">бла-бла-бла</span>'

    assert result == wiki_parser.toHtml(text)


def test_color_value_repeat_01(wiki_parser: Parser) -> None:
    text = 'текст %color=#11AA55%бла-бла-бла%% текст %color="#11AA55"%бла-бла-бла%%'
    result = 'текст <span style="color: #11AA55;">бла-бла-бла</span> текст <span style="color: #11AA55;">бла-бла-бла</span>'

    assert result == wiki_parser.toHtml(text)


def test_color_value_number(wiki_parser: Parser) -> None:
    text = "текст %#11AA55%бла-бла-бла%% текст"
    result = 'текст <span style="color: #11aa55;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_bgcolor_value_number_01(wiki_parser: Parser) -> None:
    text = "текст %bgcolor=#11AA55%бла-бла-бла%% текст"
    result = 'текст <span style="background-color: #11AA55;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_bgcolor_value_number_02(wiki_parser: Parser) -> None:
    text = 'текст %bgcolor="#11AA55"%бла-бла-бла%% текст'
    result = 'текст <span style="background-color: #11AA55;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_bgcolor_value_name(wiki_parser: Parser) -> None:
    text = 'текст %bgcolor="red"%бла-бла-бла%% текст'
    result = 'текст <span style="background-color: red;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_bgcolor_standard_name_01(wiki_parser: Parser) -> None:
    text = "текст %bg-red%бла-бла-бла%% текст"
    result = 'текст <span style="background-color: red;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_bgcolor_standard_name_02(wiki_parser: Parser) -> None:
    text = "текст %bg_red%бла-бла-бла%% текст"
    result = 'текст <span style="background-color: red;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_color_bgcolor_standard(wiki_parser: Parser) -> None:
    text = "текст %blue bg_red%бла-бла-бла%% текст"
    result = 'текст <span style="color: blue; background-color: red;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_color_bgcolor_01(wiki_parser: Parser) -> None:
    text = "текст %blue bgcolor=red%бла-бла-бла%% текст"
    result = 'текст <span style="color: blue; background-color: red;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_user_style_01(wiki_parser: Parser) -> None:
    text = 'текст %style="font-weight: bold;"%бла-бла-бла%% текст'
    result = 'текст <span style="font-weight: bold;">бла-бла-бла</span> текст'

    assert result == wiki_parser.toHtml(text)


def test_inline_user_style_02(wiki_parser: Parser) -> None:
    text = 'текст %blue style="font-weight: bold"%бла-бла-бла%% текст'
    result = (
        'текст <span style="color: blue; font-weight: bold;">бла-бла-бла</span> текст'
    )

    assert result == wiki_parser.toHtml(text)


def test_inline_user_style_03(wiki_parser: Parser) -> None:
    text = "текст %style=\"font-family:'Times New Roman'\"%бла-бла-бла%% текст"
    result = (
        "текст <span style=\"font-family:'Times New Roman';\">бла-бла-бла</span> текст"
    )

    assert result == wiki_parser.toHtml(text)


def test_multiline_01(wiki_parser: Parser) -> None:
    text = """текст
%class-red%
бла-бла-бла
бла-бла-бла
%% текст
"""
    result = text
    assert result == wiki_parser.toHtml(text)


def test_multiline_02(wiki_parser: Parser) -> None:
    text = """текст
%class-red% текст
бла-бла-бла
%%
"""
    result = """текст
<span class="class-red"> текст
бла-бла-бла
</span>
"""
    assert result == wiki_parser.toHtml(text)


def test_multiline_03_space_line_start(wiki_parser: Parser) -> None:
    text = """текст
   %class-red%
бла-бла-бла
%%
"""
    result = text
    assert result == wiki_parser.toHtml(text)


def test_multiline_04_space_line_start(wiki_parser: Parser) -> None:
    text = """текст
%class-red%
бла-бла-бла
    %%
"""
    result = text
    assert result == wiki_parser.toHtml(text)


def test_multiparagraph_01(wiki_parser: Parser) -> None:
    text = """текст
%class-red%
бла-бла-бла

бла-бла-бла
%% текст
"""
    result = text
    assert result == wiki_parser.toHtml(text)


def test_inline_noparse_01(wiki_parser: Parser) -> None:
    text = "текст %class-red%бла-бла-бла[=%%=] текст"
    result = "текст %class-red%бла-бла-бла%% текст"
    assert result == wiki_parser.toHtml(text)


def test_noparse_02(wiki_parser: Parser) -> None:
    text = "текст %class-red%бла-бла-бла [= =]%% текст"
    result = 'текст <span class="class-red">бла-бла-бла  </span> текст'
    assert result == wiki_parser.toHtml(text)


def test_noparse_03(wiki_parser: Parser) -> None:
    text = "текст %class-red%бла-бла-бла [= =]%% текст %class-red%бла-бла-бла%%"
    result = 'текст <span class="class-red">бла-бла-бла  </span> текст <span class="class-red">бла-бла-бла</span>'
    assert result == wiki_parser.toHtml(text)


def test_inline_invalid_01_space(wiki_parser: Parser) -> None:
    text = "текст % class-red%бла-бла-бла%% текст"
    result = text
    assert result == wiki_parser.toHtml(text)


def test_invalid_02_space(wiki_parser: Parser) -> None:
    text = "текст %1class-red%бла-бла-бла%% текст"
    result = text
    assert result == wiki_parser.toHtml(text)


def test_invalid_03_space(wiki_parser: Parser) -> None:
    text = "текст %русс-red%бла-бла-бла%% текст"
    result = text
    assert result == wiki_parser.toHtml(text)


def test_thumbnail_before(single_wiki_page: WikiPage, wiki_parser: Parser) -> None:
    Attachment(single_wiki_page).attach(["testdata/images/icon.png"])

    text = "текст %thumb width=32%Attach:icon.png%% %class-red%бла-бла-бла%% текст"
    expected_regex = 'текст <a href="__attach/icon\\.png"><img src="__attach/__thumb/th_width_32_icon\\.png\\?rnd=\\d+"/></a> <span class="class-red">бла-бла-бла</span> текст'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_thumbnail_after(single_wiki_page: WikiPage, wiki_parser: Parser) -> None:
    Attachment(single_wiki_page).attach(["testdata/images/icon.png"])

    text = "текст %class-red%бла-бла-бла%% текст %thumb width=32%Attach:icon.png%%"
    expected_regex = 'текст <span class="class-red">бла-бла-бла</span> текст <a href="__attach/icon\\.png"><img src="__attach/__thumb/th_width_32_icon\\.png\\?rnd=\\d+"/></a>'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_thumbnail_inside(single_wiki_page: WikiPage, wiki_parser: Parser) -> None:
    Attachment(single_wiki_page).attach(["testdata/images/icon.png"])

    text = "текст %class-red%бла-бла-бла %thumb width=32%Attach:icon.png%%%% текст"
    expected_regex = 'текст <span class="class-red">бла-бла-бла <a href="__attach/icon\\.png"><img src="__attach/__thumb/th_width_32_icon\\.png\\?rnd=\\d+"/></a></span> текст'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_thumbnail_between(single_wiki_page: WikiPage, wiki_parser: Parser) -> None:
    Attachment(single_wiki_page).attach(["testdata/images/icon.png"])

    text = "текст %class-red%бла-бла-бла%% текст %thumb width=32%Attach:icon.png%% %class-red%бла-бла-бла%%"
    expected_regex = 'текст <span class="class-red">бла-бла-бла</span> текст <a href="__attach/icon\\.png"><img src="__attach/__thumb/th_width_32_icon\\.png\\?rnd=\\d+"/></a> <span class="class-red">бла-бла-бла</span>'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_thumbnail_serial(single_wiki_page: WikiPage, wiki_parser: Parser) -> None:
    Attachment(single_wiki_page).attach(["testdata/images/icon.png"])

    text = "текст %class-red%бла-бла-бла%% текст %thumb width=32%Attach:icon.png%% %class-red%бла-бла-бла%% %thumb width=32%Attach:icon.png%%"
    expected_regex = 'текст <span class="class-red">бла-бла-бла</span> текст <a href="__attach/icon\\.png"><img src="__attach/__thumb/th_width_32_icon\\.png\\?rnd=\\d+"/></a> <span class="class-red">бла-бла-бла</span> <a href="__attach/icon\\.png"><img src="__attach/__thumb/th_width_32_icon.png\\?rnd=\\d+"/></a>'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_style_color_name() -> None:
    style_generator = StyleGenerator({})
    params = [("red", "")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "color: red;"


def test_style_color_name_param() -> None:
    style_generator = StyleGenerator({})
    params = [("color", "red")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "color: red;"


def test_style_color_value_01() -> None:
    style_generator = StyleGenerator({})
    params = [("color", "#1A5")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "color: #1A5;"


def test_style_color_value_02() -> None:
    style_generator = StyleGenerator({})
    params = [("color", "#11AA55")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "color: #11AA55;"


def test_style_color_value_many() -> None:
    style_generator = StyleGenerator({})

    params_1 = [("color", "#11AA55")]
    styles_info = style_generator.getStyle(params_1)
    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "color: #11AA55;"

    params_2 = [("color", "#22BB66")]
    styles_info = style_generator.getStyle(params_2)
    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "color: #22BB66;"


def test_style_bgcolor_name() -> None:
    style_generator = StyleGenerator({})
    params = [("bgcolor", "red")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "background-color: red;"


def test_style_bgcolor_value() -> None:
    style_generator = StyleGenerator({})
    params = [("bgcolor", "#10AA30")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "background-color: #10AA30;"


def test_style_bgcolor_name_01() -> None:
    style_generator = StyleGenerator({})
    params = [("bg-red", "")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "background-color: red;"


def test_style_bgcolor_name_02() -> None:
    style_generator = StyleGenerator({})
    params = [("bg_red", "")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "background-color: red;"


def test_style_color_name_repeat_01() -> None:
    style_generator = StyleGenerator({})
    params = [("bg-red", ""), ("bg-red", "")]

    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "background-color: red;"


def test_style_color_bgcolor_name_01() -> None:
    style_generator = StyleGenerator({})
    params = [("red", ""), ("bg_blue", "")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "color: red; background-color: blue;"


def test_style_color_bgcolor_name_02() -> None:
    style_generator = StyleGenerator({})
    params = [("red", ""), ("bgcolor", "#10aa30")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "color: red; background-color: #10aa30;"


def test_user_style__01() -> None:
    style_generator = StyleGenerator({})
    params = [("style", "font-weight: bold;")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "font-weight: bold;"


def test_user_style_02() -> None:
    style_generator = StyleGenerator({})
    params = [("style", "font-weight: bold;"), ("red", "")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "color: red; font-weight: bold;"


def test_user_style_03() -> None:
    style_generator = StyleGenerator({})
    params = [("style", "font-weight: bold"), ("red", "")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == "color: red; font-weight: bold;"


def test_user_style_04() -> None:
    style_generator = StyleGenerator({})
    params = [("style", "font-weight: bold;"), ("red", ""), ("bg-blue", "")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == []
    assert (
        styles_info.user_css == "color: red; background-color: blue; font-weight: bold;"
    )


def test_custom_style_01_empty() -> None:
    style_generator = StyleGenerator({})
    params = [("my-red", "")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {}
    assert styles_info.unknown_classes == ["my-red"]
    assert styles_info.user_css == ""


def test_custom_style_02() -> None:
    style_generator = StyleGenerator({"my-red": "test"})
    params = [("my-red", "")]
    styles_info = style_generator.getStyle(params)

    assert styles_info.custom_classes == {"my-red": "test"}
    assert styles_info.unknown_classes == []
    assert styles_info.user_css == ""
