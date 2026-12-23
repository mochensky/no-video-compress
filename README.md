# No Video Compress

<p align="center">
  <img src="assets/icon.png" alt="No Video Compress" width="160">
</p>

A plugin for [exteraGram](http://t.me/exteraGram) and [AyuGram](https://t.me/ayugram) that sends videos from the gallery in their original quality, without a second round of compression. The video still plays right in the chat.

> [!NOTE]
> Requires **exteraGram [13.1.1+](https://t.me/exteraReleases/160)** or **AyuGram [2026.11.04+](https://t.me/AyuGramReleases/65)** on Android.

## Contents

- [Features](#features)
- [Quick start](#quick-start)
- [Sending a video](#sending-a-video)
- [How Auto mode works](#how-auto-mode-works)
- [Settings](#settings)
- [Limitations](#limitations)
- [Links](#links)
- [License](#license)

## Features

**Sending**

- **Original quality** - eligible videos are sent without re-encoding.
- **Plays in the chat** - the file arrives as a regular video.
- **Made for edits** - handy for edited clips, screen recordings and videos from social media.

**Control**

- **Three modes** - Auto, Original and Telegram settings.
- **Quick switching** - the mode is changed right from the attachment menu.
- **Network limits** - separate size limits for Wi-Fi and mobile data.
- **Smart mode** - leaves heavy videos to the app when re-encoding would noticeably shrink them.

**Interface**

- **19 languages** - the plugin follows Telegram's interface language.
- **Notifications** - shows the original file size when compression is skipped.

## Quick start

1. Enable plugins in **exteraGram Preferences → Plugins**.
2. Download `no_video_compress.plugin` from the [releases page](https://github.com/mochensky/no-video-compress/releases/latest).
3. Send the file to **Saved Messages**, tap it and follow the installation prompts.

## Sending a video

Open the attachment panel, select a video from the gallery and send it as usual. The plugin starts in **Auto** mode.

To switch modes, open **⋮** in the attachment panel and tap **Video | Auto**. Each tap cycles through the modes, the label shows the current one.

| Mode | What happens |
| --- | --- |
| **Auto** | The plugin checks the file size, network, codec and Smart mode settings. |
| **Original** | Re-encoding is skipped for eligible videos regardless of size, codec or network. |
| **Telegram settings** | The app decides how to process the video. |

The selected mode is saved and applies to subsequent videos. It can also be changed in the plugin settings. A video that is already being sent keeps the mode it was sent with. If a video was sent compressed before, choosing **Original** uploads the source file again.

## How Auto mode works

The original file must fit the size limit of the current network and use an allowed video codec.

By default, the limit is **100 MB on Wi-Fi** and **50 MB on mobile data**. Ethernet uses the Wi-Fi limit. If Android can't identify the connection type, the mobile limit applies to metered connections and the Wi-Fi limit to unmetered ones.

With **Smart mode** enabled, the app processes an eligible video when **both** conditions apply:

- the original file averages more than **8 Mbps**;
- re-encoding is expected to reduce the file size by more than **10%**.

For example, an 80 MB H.264 video on Wi-Fi stays original if re-encoding would only reduce it to 76 MB. On mobile data the same video exceeds the 50 MB limit, so the app handles it. Choose **Original** to send it at full quality on either network.

## Settings

| Setting | Default | What it controls |
| --- | --- | --- |
| Skip compression | On | Enables the plugin's processing rules and mode switcher. |
| Mode | Auto | Auto, Original or Telegram settings, the same as in the attachment menu. |
| Smart mode | On | Adds the bitrate and estimated savings checks in Auto mode. |
| Video codecs | H.264 + H.265 (HEVC) | H.264 only, both codecs or any detected video codec. |
| Wi-Fi, MB | 100 | Maximum original file size on Wi-Fi in Auto mode. |
| Mobile data, MB | 50 | Maximum original file size on mobile data in Auto mode. |
| Attachment menu button | On | Shows the mode switcher in the **⋮** menu. |
| Notifications | On | Shows the original file size when compression is skipped. |

## Limitations

- Only local `.mp4` and `.m4v` files are supported.
- Trimmed, cropped, muted or edited videos (volume, effects) are processed by the app as usual to keep your changes.
- Stories and round video messages use the standard processing.
- On some devices the client can't install plugin hooks. The attachment menu button is not available there, so choose the mode in the settings.

Found a bug? [Open an issue](https://github.com/mochensky/no-video-compress/issues) and attach the error log, the name of your client and its version.

## Links

- [exteraGram Utilities](https://t.me/exteraPluginsSup/1380)
- [Sticker, Emoji & GIF Exporter](https://github.com/mochensky/sticker-emoji-gif-exporter) - another plugin by the same author

## License

MIT
