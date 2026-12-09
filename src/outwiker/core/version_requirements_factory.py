
from .version_requirements import Requirements
from .version_xmlrequirements import XmlRequirements


class RequirementsFactory:
    @classmethod
    def fromXmlRequirements(
        cls, requirements: XmlRequirements | None
    ) -> Requirements:
        if requirements is None:
            return Requirements([], [])

        os_list = requirements.os_list[:]
        api_list = requirements.api_list[:]
        return Requirements(os_list, api_list)
