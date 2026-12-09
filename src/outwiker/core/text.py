
from typing import Any


def dictToStr(paramsDict: dict[str, Any]) -> str:
    """
    Return string like param_1="value1" param_2='value "" with double quotes'...
    """
    items = []
    for name, value in paramsDict.items():
        valueStr = str(value)

        hasSingleQuote = "'" in valueStr
        hasDoubleQuote = '"' in valueStr

        if hasSingleQuote and hasDoubleQuote:
            valueStr = valueStr.replace('"', '\\"')
            quote = '"'
        elif hasDoubleQuote:
            quote = "'"
        else:
            quote = '"'

        paramStr = f"{name}={quote}{valueStr}{quote}"

        items.append(paramStr)

    items.sort()
    return ", ".join(items)
