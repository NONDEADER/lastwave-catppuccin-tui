# Catppuccin TUI · Mocha

A community theme for Firebird / LastWave Desktop, inspired by the Mocha flavor of [Catppuccin's Spotify TUI port](https://github.com/catppuccin/spotify-tui).

Version **0.1.2** targets **LastWave Desktop 2.6.0**, plugin API **1**. It styles the existing interface: a dedicated split-pane terminal workspace is a possible later addition.

![Library component preview with fictional tracks](previews/library.png)

## Install locally

1. Open **Store → Plugins & Themes → Install Local** in Firebird / LastWave Desktop.
2. Select **Choose File(s)** and select `manifest.json` and `theme.css` together. Check that the installer lists both files.
3. Select **Install & Activate**. The installed theme appears as **Catppuccin TUI · Mocha**, version **0.1.2**.

To return to the built-in appearance, deactivate the theme. Reinstall the same two files after editing the CSS; the installer does not watch the source folder.

No compilation, JavaScript, remote fonts, images, or network requests are required by the theme. Install JetBrains Mono or Cascadia Code if you prefer them; the theme falls back to a locally available monospace font. Icon fonts keep their own font families.

## Design

| Role | Mocha color |
| --- | --- |
| Canvas | Base `#1e1e2e` |
| Navigation and dock | Mantle `#181825` |
| Primary text | Text `#cdd6f4` |
| Panel outlines | Overlay 0 `#6c7086` |
| Playing track and primary action | Mauve `#cba6f7` |
| Selection, focus, and headings | Lavender `#b4befe` |
| Progress and success | Green `#a6e3a1` |
| Hover accent | Pink `#f5c2e7` |

Flat surfaces, thin outlines, square corners, and monospace typography echo a terminal interface. Version 0.1.1 squares panels, cards, tabs, buttons, badges, fields, menus, dialogs, tooltips, and switch tracks/thumbs. Version 0.1.2 also squares the title-bar profile picture, including its initials and icon fallbacks. Artist portraits, spinners, and general slider knobs retain their shape; dock progress handles remain square. Native playback controls, window controls, navigation, virtual list geometry, responsive behavior, and dialog scrolling remain in Firebird's components. The theme does not add terminal keybindings.

Most styling uses `--lw-*` tokens and verified `data-lw` hooks. A few existing component classes are needed for dock progress, settings groups, and menus; recheck those selectors when updating Firebird. Lyrics only change the active-line ink, preserving karaoke animation and layout. Snippets and palettes can override these colors; disable overlapping plugins when comparing the intended appearance.

## Development and validation

Use an up-to-date Firebird checkout on a separate branch. See `scripts/README.md` for the component preview and native Linux WebKitGTK checks. Preview tracks are fictional test data rendered by Firebird's actual components; no account or audio playback is needed.

The `previews/` images are 1280×800 component-preview captures with fictional tracks. They demonstrate the library, settings, and [storefront](previews/store.png) appearance; they are not screenshots of an active music session.

Version 0.1.1 was checked in headless Chromium using Firebird's components. Library and settings checks confirmed active CSS, saved activation, and no horizontal overflow; library rows retained their 54px height. The refreshed screenshots show square controls and storefront surfaces. Packaged-app testing of this version remains pending.

Local installation of version 0.1.0 was checked in the official Linux app from `LastWave-Desktop-Linux-x64`, using a temporary profile. Importing both files installed and activated the correct theme and version. The installed CSS matched the source, the enabled state was saved, and rendered text used JetBrains Mono and Mocha colors. Playback and activation after restarting the packaged app were not independently verified.

Component checks used Firebird commit `158854d64e305e2d8ac5b99a4dbe1881bc8ff47a` and WebKitGTK **2.52.6** on Linux. Completed checks exercised activation/deactivation, settings, now-playing, dialog scrolling, 54px virtual rows, small viewports, and 125% scaling. The expanded ten-scenario runner is not fully passing: the latest run passed five scenarios before a GTK window-sizing timeout; earlier runs also had keyboard-focus synchronization failures. Automated results do not establish packaged-app keyboard-focus behavior. A separate browser check confirmed conflict detection for an overlapping color snippet and restoration of the built-in appearance when the theme was disabled.

![Settings component preview](previews/settings.png)

## Publishing

Version **0.1.2** is available for local installation from [NONDEADER/lastwave-catppuccin-tui](https://github.com/NONDEADER/lastwave-catppuccin-tui). Marketplace listing requires a pull request to `Clash-Projects/lastwave-plugins`, following [Making plugins for LastWave](https://github.com/Clash-Projects/lastwave-plugins/blob/main/CREATING-PLUGINS.md#publishing-to-the-store):

1. Keep the manifest and registry metadata aligned, including maintainer `NONDEADER`, version, and update date.
2. Pin the published release's full 40-character commit SHA in an external registry entry. Future updates require a new registry PR with the new version, date, and SHA.
3. Include up to 10 previews (this version includes three 16:10 component captures). The current registry also accepts an empty previews array and displays the color swatch instead.
4. Report the validation performed and remaining limits. Packaged-app playback, restart, and keyboard-focus checks remain unverified by the automated checks; see above.

No registry entry or upstream application changes are required for local installation.

## Credits

The Mocha palette and color-role inspiration come from [Catppuccin](https://github.com/catppuccin/catppuccin) and [catppuccin/spotify-tui](https://github.com/catppuccin/spotify-tui), under the MIT license. Their copyright notice is retained in `LICENSE`. This community project is not an official Catppuccin port and is not affiliated with Spotify.
