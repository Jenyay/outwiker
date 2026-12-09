

class LinkCreator:
    def __init__(self, config):
        """
        config - экземпляр класса WikiConfig
        """
        self._config = config

    def create(self, link, comment):
        if len(comment.strip()) == 0 or link.strip() == comment.strip():
            return self._createCompactStyle(link)

        if self._config.linkStyleOptions.value == 1:
            return self._createForStyle1(link, comment)

        return self._createForStyle0(link, comment)

    def _createCompactStyle(self, link):
        return f"[[{link}]]"

    def _createForStyle0(self, link, comment):
        return f"[[{comment} -> {link}]]"

    def _createForStyle1(self, link, comment):
        return f"[[{link} | {comment}]]"
