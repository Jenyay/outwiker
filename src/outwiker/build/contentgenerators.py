
from io import StringIO


class DebChangelogGenerator:
    """
    Generator of the debian changelog
    """
    def __init__(self, appinfo, maintainer, maintainer_email):
        """
        appinfo - instance of the AppInfo class
        """
        assert appinfo is not None
        self._appinfo = appinfo
        self._maintainer = maintainer
        self._maintainer_email = maintainer_email

    def make(self, distribname, date_str):
        buf = StringIO()
        self._appendHeading(buf, distribname)
        self._appendChangelog(buf)
        self._appendFooter(buf, date_str)
        return buf.getvalue().strip()

    def _appendFooter(self, buf, date_str):
        footer = f' -- {self._maintainer} <{self._maintainer_email}>  {date_str}'
        buf.write(footer)

    def _appendChangelog(self, buf):
        verinfo = self._appinfo.versionsList[0]
        if not verinfo.changes:
            buf.write('  * \n\n')
        else:
            for change in verinfo.changes:
                buf.write(f'  * {change}\n')
            buf.write('\n')

    def _appendHeading(self, buf, distribname):
        currentVersion = self._appinfo.currentVersion
        if currentVersion is None:
            raise ValueError('Current version is None')

        version_str = f'{currentVersion[0]}.{currentVersion[1]}.{currentVersion[2]}+{currentVersion[3]}'
        header = f'outwiker ({version_str}~{distribname}) {distribname}; urgency=medium'
        buf.write(header)
        buf.write('\n\n')
