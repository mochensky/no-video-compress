class ConversionHook(MethodHook):
    def __init__(self, plugin):
        self.plugin = plugin

    def after_hooked_method(self, param):
        try:
            if param.getResult() and self.plugin.can_skip(param.thisObject):
                param.setResult(False)
        except Exception as error:
            self.plugin.log("Video check: " + type(error).__name__)


class AttachmentHook(MethodHook):
    def __init__(self, plugin):
        self.plugin = plugin

    def after_hooked_method(self, param):
        try:
            menu = get_private_field(param.thisObject, "selectedMenuItem")
            if menu is not None:
                self.plugin.track_menu(menu)
                self.plugin.prepare_menu(menu)
        except Exception as error:
            self.plugin.log("Attachment menu: " + type(error).__name__)


class MenuHook(MethodHook):
    def __init__(self, plugin):
        self.plugin = plugin

    def before_hooked_method(self, param):
        try:
            self.plugin.prepare_menu(param.thisObject)
        except Exception as error:
            self.plugin.log("Video menu: " + type(error).__name__)


class LanguageHook(MethodHook):
    def __init__(self, plugin):
        self.plugin = plugin

    def after_hooked_method(self, param):
        run_on_ui_thread(self.plugin.refresh_language, 300)
