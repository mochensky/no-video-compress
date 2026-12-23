import re
import time
from threading import RLock
from types import SimpleNamespace

from android.media import MediaExtractor
from android.os import Looper
from android_utils import OnClickListener, run_on_ui_thread
from base_plugin import BasePlugin, HookResult, HookStrategy, MethodHook
from client_utils import get_last_fragment
from hook_utils import get_private_field
from java import cast, jclass
from java.io import File
from java.lang import Class
from org.telegram.messenger import ApplicationLoader, LocaleController, R
from ui.bulletin import BulletinHelper
from ui.settings import Text, Header, Switch, Selector, Input, Divider

__id__ = "no_video_compress"
__name__ = "No Video Compress"
__description__ = "Отправляйте видео без сжатия. Режим можно выбрать в меню вложений."
__author__ = "@mochensky"
__version__ = "1.2.0"
__icon__ = "no_video_compress/0"
__min_version__ = "13.1.1"
__category__ = ["media", "tools"]

MENU_ID = 918273
MIB = 1024 * 1024
SOURCE_BITRATE = -2
SENT_KEY = re.compile(r"(.+\.(?:mp4|m4v))(\d+)_\d+_(?:-1|0)_-1(?:_\d+)?", re.I | re.S)
MAX_BITRATE = 8000000
MIN_SAVING = 0.9
NOTIFY_EVERY = 60
CODEC_CACHE = 32

AUTO, ORIGINAL, TELEGRAM = 0, 1, 2
MODES = ("auto", "original", "telegram")
CODECS = (("video/avc",), ("video/avc", "video/hevc"), None)
