from collections.abc import Iterable


class Requirements:
    """
    Plug-in's requirements
    """

    def __init__(self, os_list: list[str], api_list: list[Iterable[int]]):
        """
        os_list - list of the supported OS
        api_list - list of Version instances with supported API versions.
        """
        self.os_list = os_list[:]
        self.api_list = api_list[:]
