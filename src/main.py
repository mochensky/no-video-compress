class NoVideoCompressPlugin(BasePlugin):
    def on_plugin_load(self):
        self.active = True
        self.lock = RLock()
        self.codecs = {}
        self.decisions = {}
        self.notified = {}
        self.menus = {}
        self.ref = jclass("java.lang.ref.WeakReference")
        self.system = jclass("java.lang.System")

        self.hooked = self.install_video_hooks()
        if not self.hooked:
            self.log("Hooks unavailable, videos are changed when a message is sent")
            self.add_on_send_message_hook()

        try:
            alert = java_class("org.telegram.ui.Components.ChatAttachAlert")
            item = java_class("org.telegram.ui.ActionBar.ActionBarMenuItem")
            self.hook_all_constructors(alert, AttachmentHook(self))
            self.hook_all_methods(item, "toggleSubMenu", MenuHook(self))
        except Exception as error:
            self.log("Attachment menu unavailable: " + str(error))

        try:
            locale = java_class("org.telegram.messenger.LocaleController")
            self.hook_all_methods(locale, "applyLanguage", LanguageHook(self))
        except Exception as error:
            self.log("Language hook unavailable: " + str(error))

        run_on_ui_thread(self.refresh_language, 300)

    def install_video_hooks(self):
        try:
            media = java_class("org.telegram.messenger.MediaController")
            self.hook_all_methods(media, "scheduleVideoConvert", SourceGuardHook(self))
        except Exception as error:
            self.log("Source guard unavailable: " + str(error))

        try:
            storage = java_class("org.telegram.messenger.MessagesStorage")
            self.hook_all_methods(storage, "getSentFile", SentFileHook(self))
        except Exception as error:
            self.log("Sent file check unavailable: " + str(error))

        try:
            info = java_class("org.telegram.messenger.VideoEditedInfo")
            return bool(self.hook_all_methods(info, "needConvert", ConversionHook(self)))
        except Exception as error:
            self.log("Video hook unavailable: " + str(error))
            return False

    def on_plugin_unload(self):
        self.active = False
        items, self.menus = [refs[1] for refs in self.menus.values()], {}
        self.decisions.clear()
        self.codecs.clear()
        self.notified.clear()

        def clean_menus():
            for item_ref in items:
                try:
                    item = item_ref.get()
                    if item is None:
                        continue

                    item.setVisibility(8)
                    item.setOnClickListener(None)
                    parent = item.getParent()
                    if parent is not None:
                        parent.removeView(item)
                except Exception as error:
                    self.log("Remove button: " + str(error))

        run_on_ui_thread(clean_menus)

    def refresh_language(self):
        if not self.active:
            return

        language = telegram_language()
        if language != self.get_setting("_ui_language", ""):
            self.set_setting("_ui_language", language, reload_settings=True)

    def choice(self, key, default, count):
        try:
            value = int(self.get_setting(key, default))
        except (ValueError, TypeError):
            return default

        return value if 0 <= value < count else default

    def current_mode(self):
        return self.choice("mode", AUTO, len(MODES))

    def mode_text(self):
        t = strings()
        return t["label"] + " | " + t[MODES[self.current_mode()]]

    def track_menu(self, menu):
        self.menus = {key: refs for key, refs in self.menus.items() if refs[0].get() is not None}
        key = int(self.system.identityHashCode(menu))
        if key in self.menus:
            return

        item = menu.addSubItem(MENU_ID, getattr(R.drawable, "msg_video", 0), self.mode_text())
        item_ref = self.ref(item)
        self.menus[key] = (self.ref(menu), item_ref)

        def click(*_):
            view = item_ref.get()
            if not self.active or view is None:
                return

            self.set_setting("mode", (self.current_mode() + 1) % len(MODES))
            view.setText(self.mode_text())

        item.setOnClickListener(OnClickListener(click))

    def prepare_menu(self, menu):
        refs = self.menus.get(int(self.system.identityHashCode(menu)))
        if refs is None or refs[0].get() != menu:
            return

        item = refs[1].get()
        if item is None:
            return

        visible = (
            self.active
            and self.get_setting("enabled", True)
            and self.get_setting("show_menu", True)
        )
        item.setVisibility(0 if visible else 8)
        if visible:
            item.setText(self.mode_text())

    def max_bytes(self):
        key, default = ("max_mb_mobile", 50) if mobile_network() else ("max_mb", 100)
        try:
            limit = int(str(self.get_setting(key, str(default))).strip())
        except (ValueError, TypeError):
            limit = default

        return (limit if limit > 0 else default) * MIB

    def cached_codec(self, path, size, modified):
        key = (path, size, modified)
        with self.lock:
            codec = self.codecs.get(key)

        if codec is None:
            codec = video_codec(path)
            if codec:
                with self.lock:
                    if len(self.codecs) >= CODEC_CACHE:
                        self.codecs.pop(next(iter(self.codecs)))

                    self.codecs[key] = codec

        return codec

    def worth_converting(self, video, size):
        duration = float(video.originalDuration) / 1000000
        if duration <= 0:
            return False

        expected = max(video.estimatedSize, video.bitrate * duration / 8)
        return expected < size * MIN_SAVING and size * 8 / duration > MAX_BITRATE

    def automatic(self, video, path, size, modified):
        if size > self.max_bytes():
            return False

        if self.get_setting("smart", True) and self.worth_converting(video, size):
            return False

        allowed = CODECS[self.choice("codecs", 1, len(CODECS))]
        codec = self.cached_codec(path, size, modified)
        return bool(codec) and (allowed is None or codec in allowed)

    def can_skip(self, video):
        if not self.active or not self.get_setting("enabled", True) or has_edits(video):
            return False

        path = str(video.originalPath or "")
        if not path.lower().endswith((".mp4", ".m4v")):
            return False

        file = File(path)
        size = file.length()
        if size <= 0:
            return False

        mode = self.current_mode()
        original = mode == ORIGINAL or (
            mode == AUTO and self.automatic(video, path, size, file.lastModified())
        )
        if original:
            self.notify_original(path, size)

        return original

    def keep_original(self, video):
        key = int(self.system.identityHashCode(video))
        with self.lock:
            known = self.decisions.get(key)
            if known is not None and known.get() == video:
                return False

        if self.can_skip(video):
            video.bitrate = SOURCE_BITRATE
            return True

        with self.lock:
            self.decisions = {k: ref for k, ref in self.decisions.items() if ref.get() is not None}
            self.decisions[key] = self.ref(video)

        return False

    def can_reuse(self, key, document):
        match = SENT_KEY.fullmatch(key)
        mode = self.current_mode()
        if not match or mode == TELEGRAM or not self.get_setting("enabled", True):
            return True

        path, size = match[1], int(match[2])
        document = cast(jclass("org.telegram.tgnet.TLRPC$Document"), document)
        if mode == AUTO:
            duration = 0
            for i in range(document.attributes.size()):
                duration = max(duration, getattr(document.attributes.get(i), "duration", 0))

            video = SimpleNamespace(
                originalDuration=duration * 1000000, estimatedSize=document.size, bitrate=0
            )
            if not self.automatic(video, path, size, File(path).lastModified()):
                return True

        if document.size != size:
            return False

        self.notify_original(path, size)
        return True

    def on_send_message_hook(self, account, params):
        try:
            video, document = params.videoEditedInfo, params.document
            if (
                self.hooked
                or video is None
                or document is None
                or document.access_hash != 0
                or params.retryMessageObject is not None
                or not video.needConvert()
                or not self.can_skip(video)
            ):
                return HookResult()

            path = str(video.originalPath)
            width, height = video.originalWidth, video.originalHeight
            if video.rotationValue in (90, 270):
                width, height = height, width

            for i in range(document.attributes.size()):
                attribute = document.attributes.get(i)
                if hasattr(attribute, "supports_streaming") and width > 0 and height > 0:
                    attribute.w, attribute.h = width, height

            document.size = File(path).length()
            params.path = path
            video.bitrate = SOURCE_BITRATE
            return HookResult(strategy=HookStrategy.MODIFY, params=params)
        except Exception as error:
            self.log("Send video: " + str(error))
            return HookResult()

    def notify_original(self, path, size):
        now = time.monotonic()
        with self.lock:
            if not self.get_setting("notify", True) or now < self.notified.get(path, 0):
                return

            self.notified = {key: until for key, until in self.notified.items() if until > now}
            self.notified[path] = now + NOTIFY_EVERY

        t = strings()
        text = "%s | %.1f %s" % (t["status"], size / MIB, t["unit"])
        run_on_ui_thread(lambda: BulletinHelper.show_info(text) if self.active else None)

    def open_author_link(self, url):
        try:
            activity = get_last_fragment().getParentActivity()
            jclass("org.telegram.messenger.browser.Browser").openUrl(activity, url)
        except Exception as error:
            self.log("Author link: " + str(error))
            BulletinHelper.show_error(LocaleController.getString(R.string.ErrorOccurred))

    def create_settings(self):
        t = strings()

        return [
            Header(text=t["video"]),
            Switch(key="enabled", text=t["enabled"], default=True),
            Selector(key="mode", text=t["mode"], default=AUTO, items=[t[name] for name in MODES]),
            Switch(key="smart", text=t["smart"], default=True),
            Selector(
                key="codecs",
                text=t["codecs"],
                default=1,
                items=["H.264", "H.264 + H.265 (HEVC)", t["any"]],
            ),
            Divider(text=""),
            Header(text=t["limits"]),
            Input(key="max_mb", text="Wi-Fi, " + t["unit"], default="100"),
            Input(key="max_mb_mobile", text=t["mobile"] + ", " + t["unit"], default="50"),
            Divider(text=""),
            Header(text=t["interface"]),
            Switch(key="show_menu", text=t["menu"], default=True),
            Switch(key="notify", text=t["notify"], default=True),
            Divider(text=""),
            Header(text=t["author"]),
            Text(
                text="Telegram",
                icon="msg_channel",
                on_click=lambda *_: self.open_author_link("https://t.me/mochensky"),
            ),
            Text(
                text="GitHub",
                icon="msg_link",
                on_click=lambda *_: self.open_author_link("https://github.com/mochensky"),
            ),
            Text(
                text=t["repository"],
                icon="msg_link",
                on_click=lambda *_: self.open_author_link(
                    "https://github.com/mochensky/no-video-compress"
                ),
            ),
        ]
