import re


class StcStyle:
    """
    A set of style properties for the StyledTextCtrl class
    """

    def __init__(
        self,
        fore: str | None = None,
        back: str | None = None,
        bold: bool = False,
        italic: bool = False,
        underline: bool = False,
    ):
        self.fore = fore
        self.back = back
        self.bold = bold
        self.italic = italic
        self.underline = underline

    # TODO: Rename to __str__
    def tostr(self) -> str:
        """
        Convert the set of style parameters to a string as accepted by
            StyledTextCtrl (parameters are separated by commas)
        """
        items = []

        if self.fore is not None and len(self.fore) != 0:
            items.append(f"fore:{self.fore}")

        if self.back is not None and len(self.back) != 0:
            items.append(f"back:{self.back}")

        if self.bold:
            items.append("bold")

        if self.italic:
            items.append("italic")

        if self.underline:
            items.append("underline")

        return ",".join(items)

    @staticmethod
    def parse(string):
        """
        Create a StcStyle object from its string representation.
        Returns None if the string representation contains errors
        """
        items = [item.strip() for item in string.split(",") if len(item.strip()) != 0]

        style = StcStyle()
        for item in items:
            if item.lower().startswith("fore:"):
                style.fore = item[len("fore:") :]
                continue

            if item.lower().startswith("back:"):
                style.back = item[len("back:") :]
                continue

            if item.lower() == "bold":
                style.bold = True
                continue

            if item.lower() == "italic":
                style.italic = True
                continue

            if item.lower() == "underline":
                style.underline = True
                continue

            return None

        return style

    @staticmethod
    def checkColorString(string):
        """
        Returns True if the passed string has the format #RRGGBB
        """
        if len(string.strip()) != 7:
            return False

        return re.match(r"#[0-9a-f]{6}", string.strip().lower()) is not None
