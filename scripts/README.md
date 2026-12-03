# Preview and checks

The preview uses **actual Firebird Svelte components**, its local-file installer, and theme loader with fictional tracks. It runs on a separate loopback port and does not connect to a music account. The theme itself has no build dependency.

Install Firebird's normal development dependencies first. From this theme repository:

```bash
FIREBIRD_ROOT=/path/to/firebird node scripts/preview.mjs
```

Open `http://127.0.0.1:5191/__catppuccin`. Available query parameters:

- `view=library` (default), `settings`, `store`, `now-playing`, `empty`, or `virtual`.
- `dialog=1&long=1` opens the real plugin detail dialog with a long README.
- `zoom=1.25` exercises Firebird's UI scaling.
- `collapsed=1` exercises the collapsed rail.
- `disabled=1` deactivates the installed theme.
- `restore=1` loads saved activation from a prior visit to the same origin.
- `test=1` publishes layout measurements in `document.title` for the native runner.

The preview installs the theme in its own origin's **browser localStorage**, through `installFromLocalFiles()`. It does not write to the packaged app's plugin directory. Reopening a page refreshes the source files. The `window.ctpPreview` helpers expose the preview's stores and activation/measurement methods for interactive checks.

For native Linux layout checks, keep the preview server running and use:

```bash
python3 scripts/check-webkit.py http://127.0.0.1:5191/__catppuccin
# Without a desktop display:
xvfb-run -a python3 scripts/check-webkit.py http://127.0.0.1:5191/__catppuccin
```

Requires Python GI, GTK 3, and WebKit2 4.1. The ten scenarios exercise the themed library, saved activation, settings, now-playing, long plugin dialogs, small windows, 125% scaling, empty state, virtual rows, and deactivation. Each scenario uses a fresh GTK window and a shared ephemeral WebKit context to retain localStorage. The runner requests native ArrowDown input for table-focus checks and exits with a nonzero status on a failed assertion or timeout.

The runner captures the library and settings as 1280×800 PNGs in `previews/`, including when an assertion in that scenario fails. A screenshot is not evidence that the suite passed. These images show fictional test data.

The expanded runner is experimental. The last run on WebKitGTK 2.52.6 passed five of ten scenarios before a window-sizing timeout (the webview remained 1×1 instead of 800×600). Earlier runs also failed keyboard-focus assertions despite receiving trusted ArrowDown events. Do not report the suite as fully passing. Use the official app's local installer for packaged-app checks; successful Linux installation and the remaining validation limits are recorded in the main README.

Stop the preview server with **Ctrl+C** when finished. Closing its browser tab does not stop the server.
