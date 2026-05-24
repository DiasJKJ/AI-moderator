from dify_plugin import Plugin, DifyPluginEnv

plugin = Plugin(DifyPluginEnv(MAX_REQUEST_TIMEOUT_SEC=120))

if __name__ == "__main__":
    plugin.run()
