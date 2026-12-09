from collections.abc import Iterable


class XmlRequirements:
    """
    Plug-in's requirements
    """

    def __init__(self, os_list: list[str], api_list: list[Iterable[int]]):
        """
        os_list - list of the supported OS
        api_list - list of the list of the int with supported API versions.
        """
        self.os_list = os_list[:]
        self.api_list = api_list[:]
