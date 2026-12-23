def java_class(name):
    loader = ApplicationLoader.applicationContext.getClassLoader()
    return Class.forName(name, False, loader)


def on_main_thread():
    return bool(Looper.getMainLooper().isCurrentThread())


def has_edits(video):
    if video.muted or video.roundVideo or video.isStory or video.startTime > 0:
        return True

    if video.endTime >= 0 and (
        video.originalDuration <= 0 or video.endTime < video.originalDuration
    ):
        return True

    if any(getattr(video, field, False) for field in ("isPhoto", "isSticker", "forceFragmenting")):
        return True

    if abs(float(getattr(video, "volume", 1.0)) - 1.0) > 0.0001:
        return True

    for field in (
        "paintPath",
        "blurPath",
        "filterState",
        "cropState",
        "messagePath",
        "messageVideoMaskPath",
        "backgroundPath",
        "collage",
    ):
        if getattr(video, field, None) is not None:
            return True

    for field in ("mediaEntities", "mixedSoundInfos", "collageParts"):
        items = getattr(video, field, None)
        if items is not None and not items.isEmpty():
            return True

    return False


def video_codec(path):
    extractor = MediaExtractor()
    try:
        extractor.setDataSource(path)
        for i in range(extractor.getTrackCount()):
            mime = str(extractor.getTrackFormat(i).getString("mime"))
            if mime.startswith("video/"):
                return mime

        return None
    finally:
        extractor.release()


def mobile_network():
    try:
        manager = ApplicationLoader.applicationContext.getSystemService("connectivity")
        network = manager.getActiveNetwork()
        caps = manager.getNetworkCapabilities(network) if network is not None else None
        if caps is not None:
            if caps.hasTransport(1) or caps.hasTransport(3):
                return False

            if caps.hasTransport(0):
                return True

        return bool(manager.isActiveNetworkMetered())
    except Exception:
        return True
