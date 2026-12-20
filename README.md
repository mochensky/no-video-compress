# No Video Compress

Send videos from the gallery in their original quality and play them right in the chat. This [exteraGram](https://exteragram.app/) plugin can skip a second round of compression, which is especially useful for edited clips and screen recordings you've already exported.

[Download the plugin](https://github.com/mochensky/no-video-compress/releases) · Version **1.1.0** · Requires **exteraGram 13.1.1** or later on Android

## Installation

1. Enable plugins in **exteraGram Preferences → Plugins**.
2. Download `no_video_compress.plugin` from **Assets** on the [Releases page](https://github.com/mochensky/no-video-compress/releases).
3. Send the file to **Saved Messages** in exteraGram, tap it and follow the installation prompts.

## Sending a video

Open the attachment panel, select a video from the gallery and send it as usual. The plugin starts in **Auto** mode.

To switch modes, open **⋮** in the attachment panel and tap **Video | Auto**. Each tap cycles through the modes below. The label shows the current mode.

| Mode | What happens |
| --- | --- |
| **Auto** | The plugin checks the file size, network, codec and Smart mode settings. |
| **Original** | The plugin skips re-encoding for eligible videos regardless of size, codec or network. |
| **Telegram settings** | exteraGram decides how to process the video. |

**The selected mode also applies to subsequent videos.** Tap the menu item again to cycle back to **Auto**. Reloading the plugin also resets the mode to **Auto**.

> [!NOTE]
> The plugin supports local `.mp4` and `.m4v` files. If you trim, crop, mute, adjust the volume or add effects in exteraGram, the app processes the video as usual to preserve your edits. Stories and round video messages also use the app's standard processing.

## How Auto mode works

The original file must fit the current network's size limit and use an allowed video codec. These checks apply even when **Smart mode** is on.

By default, the limit is **100 MB on Wi-Fi** and **50 MB on mobile data**. Ethernet uses the Wi-Fi limit. If Android can't identify the connection type, the plugin uses the mobile limit for metered connections and the Wi-Fi limit for unmetered ones.

With **Smart mode** enabled, the plugin lets exteraGram process an eligible video when **both** conditions apply.

- The original file averages more than **8 Mbps**.
- Re-encoding is expected to reduce the file size by more than **10%**.

For example, an 80 MB H.264 video on Wi-Fi stays in its original quality if re-encoding would only reduce it to 76 MB. On mobile data, the same video exceeds the default 50 MB limit, so exteraGram handles it. Choose **Original** to send it at full quality on either network.

## Settings

| Setting | Default | What it controls |
| --- | --- | --- |
| Skip compression | On | Enables the plugin's processing rules and mode switcher. |
| Smart mode | On | Adds the bitrate and estimated savings checks in Auto mode. |
| Video codecs | H.264 + H.265 (HEVC) | Choose H.264 only, both codecs or any detected video codec. |
| Wi-Fi, MB | 100 | Maximum original file size on Wi-Fi in Auto mode. |
| Mobile data, MB | 50 | Maximum original file size on mobile data in Auto mode. |
| Attachment menu button | On | Shows the mode switcher in the **⋮** menu. |
| Notifications | On | Shows the original file size when the plugin skips compression. |

The plugin follows Telegram's interface language and supports 19 languages.

## Author

[Telegram](https://t.me/mochensky) · [GitHub](https://github.com/mochensky) · [Repository](https://github.com/mochensky/no-video-compress)
