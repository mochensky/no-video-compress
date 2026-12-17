# No Video Compress

A plugin for [exteraGram](https://exteragram.app/) that lets you send videos in their original quality straight from the gallery. You can skip re-encoding even when sending a video as a regular, playable message.

> [!NOTE]
> The plugin works with unedited `.mp4` and `.m4v` videos. If you trim, crop or mute a video, exteraGram processes it as usual. The same goes for stories and round video messages.

## What it does

- Keeps the original video when compression would make it bigger or save very little space.
- Lets you set separate size limits for Wi-Fi and mobile data.
- Lets you skip compression for H.264 only, H.264 and HEVC (default), or any video codec.
- Shows a notification with the file size when it skips compression. You can turn it off in the plugin settings.

## Installation

1. Enable plugins in **exteraGram Preferences → Plugins**. You'll need exteraGram 13.1.1 or later.
2. Open [Releases](https://github.com/mochensky/no_video_compress/releases) and download `no_video_compress.plugin` from **Assets** under version **1.0.0**.
3. Send the file to **Saved Messages** in exteraGram, tap it and install the plugin.

## How to use

Select a video in the gallery and send it as usual. The plugin works automatically with the default settings.

To change how you send the next video, open the **⋮** menu in the attachment panel. Tap **Next video** to cycle through the three modes.

- **Automatic** - use the plugin settings.
- **Original** - skip compression regardless of file size or codec.
- **Compressed** - let exteraGram handle compression as usual.

After the next eligible video, the menu switches back to **Automatic**.

## Smart mode

Say you have a 120 MB video and exteraGram estimates it'll take up 115 MB after compression. With **Smart mode** on, the plugin sends the original even though it's over the default Wi-Fi limit.

By default, the plugin keeps the original if compression would save **10% or less**. If it would save more, the plugin keeps the original only when the bitrate is at most **8 Mbps** and the video fits the size limit.

The default limits are **100 MB** on Wi-Fi and **50 MB** on mobile data. Android's metered network setting determines which limit applies, so a metered Wi-Fi connection uses the mobile limit.

Turn off **Smart mode** to use the size limit alone for the codecs you've selected.
