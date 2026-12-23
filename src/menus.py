class ConversionHook(MethodHook):
    def __init__(self, plugin):
        self.plugin = plugin

    def after_hooked_method(self, param):
        if not self.plugin.active or not param.getResult() or on_main_thread():
            return

        try:
            if self.plugin.keep_original(param.thisObject):
                param.setResult(False)
        except Exception as error:
            self.plugin.log("Video check: " + str(error))


class SentFileHook(MethodHook):
    def __init__(self, plugin):
        self.plugin = plugin

    def after_hooked_method(self, param):
        sent = param.getResult()
        if not self.plugin.active or sent is None:
            return

        try:
            if not self.plugin.can_reuse(str(param.args[0]), sent[0]):
                param.setResult(None)
        except Exception as error:
            self.plugin.log("Sent file: " + str(error))


class SourceGuardHook(MethodHook):
    def __init__(self, plugin):
        self.plugin = plugin

    def before_hooked_method(self, param):
        if str(param.method.getReturnType().getName()) != "boolean":
            return

        try:
            message = param.args[0]
            video = message.videoEditedInfo if message is not None else None
            if video is None or not video.originalPath:
                return

            if str(message.messageOwner.attachPath or "") == str(video.originalPath):
                video.bitrate = SOURCE_BITRATE
                param.setResult(False)
        except Exception as error:
            self.plugin.log("Source guard: " + str(error))


class AttachmentHook(MethodHook):
    def __init__(self, plugin):
        self.plugin = plugin

    def after_hooked_method(self, param):
        if not self.plugin.active:
            return

        try:
            menu = get_private_field(param.thisObject, "selectedMenuItem")
            if menu is not None:
                self.plugin.track_menu(menu)
                self.plugin.prepare_menu(menu)
        except Exception as error:
            self.plugin.log("Attachment menu: " + str(error))


class MenuHook(MethodHook):
    def __init__(self, plugin):
        self.plugin = plugin

    def before_hooked_method(self, param):
        if not self.plugin.active:
            return

        try:
            self.plugin.prepare_menu(param.thisObject)
        except Exception as error:
            self.plugin.log("Video menu: " + str(error))


class LanguageHook(MethodHook):
    def __init__(self, plugin):
        self.plugin = plugin

    def after_hooked_method(self, param):
        run_on_ui_thread(self.plugin.refresh_language, 300)
