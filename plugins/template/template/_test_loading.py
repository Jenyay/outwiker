from outwiker.tests.plugins.basepluginloading import BasePluginLoadingTests


class TestPluginNameLoading(BasePluginLoadingTests):
    def get_plugin_dir(self):
        """
        Must return path to plugin
        """
        return "plugins/pluginname"

    def get_plugin_name(self):
        """
        Must return plugin name
        """
        return "PluginName"
