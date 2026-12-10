# share-frame

**A share-area frame for [Omarchy](https://omarchy.org).** It draws a click-through
colored border around the screen region you share in Teams, Meet, Zoom or OBS. It
also makes the share portal send exactly that region, so the call shows only
what is inside the frame.

The border sits just **outside** the shared rectangle, so it never shows up in the share.
It is useful most on ultrawide monitors, where sharing the whole screen is too much.

![share-frame demo: choose "share-frame area" in the share dialog and the call shows only the framed region](docs/demo.gif)

Design details: [docs/SPEC.md](docs/SPEC.md).

## Install (Omarchy plugin)

Install the dependencies first. Omarchy ships most of them.

```sh
omarchy-pkg-add python-gobject gtk4 gtk4-layer-shell slurp pipewire
```

Add the plugin:

```sh
omarchy plugin add https://github.com/daniell0gda/share-frame --enable
```

A frame icon appears in the bar. On first load the plugin:

- links `share-frame` into `~/.local/bin`
- writes its own picker launcher, `~/.local/bin/share-frame-picker`
- adds a **share frame** entry to the app launcher
- starts a watcher that hides the frame after a share of the frame area stops

It does **not** edit your Hyprland config by itself. To share the frame area, the screen
share portal must know the picker. The bar icon shows a tooltip asking for this. When you
click it, the plugin adds one `custom_picker_binary` line to `~/.config/hypr/xdph.conf`
(a backup is kept) and restarts `xdg-desktop-portal-hyprland`. If you already set another
`custom_picker_binary`, the plugin leaves it alone and tells you the line to change.

If a package is missing, the bar icon tells you which one. Click it to install.

Update:

```sh
omarchy plugin update io.github.daniell0gda.share-frame
omarchy restart shell
```

The shell restart loads the new bar icon code. Without it, the old code keeps running.

Remove (run the uninstaller first, so the portal setting is cleaned up):

```sh
~/.config/omarchy/plugins/io.github.daniell0gda.share-frame/uninstall.sh
omarchy plugin remove io.github.daniell0gda.share-frame
```

Even if you skip the uninstaller, screen sharing keeps working. The installed picker
launcher falls back to the normal picker when share-frame is gone.

Requirements: Omarchy with plugin support (tested on 4.0), Hyprland and
`xdg-desktop-portal-hyprland`.

### Install without the plugin system

Any Hyprland setup works for the frame itself:

```sh
git clone https://github.com/daniell0gda/share-frame ~/.local/share/share-frame
~/.local/share/share-frame/install.sh
```

The installer asks before it edits `~/.config/hypr/xdph.conf`. Use `install.sh --register-portal` to answer yes without a prompt.

## Use

1. Draw the area: right click the bar icon, or run `share-frame pick`.
2. In Teams, start a screen share.
3. In the dialog, choose **share-frame area** (`Enter` or `1`).

The call now shows exactly the inside of the frame.

| Bar icon | Action |
|---|---|
| Left click | Show or hide the frame |
| Right click | Draw a new region |
| Middle click | Edit: move and resize the frame |

### Share dialog

When an app asks to share, a small dialog appears:

- **share-frame area** (`Enter` or `1`): shares exactly the inside of the frame
  (shows the frame if it is hidden).
- **Screen / window / region…** (`2`): opens your normal picker
  (`hyprland-preview-share-picker`, else `hyprland-share-picker`; override with
  `SHARE_FRAME_FALLBACK_PICKER`).

Chromium (and so Teams in the browser) asks the portal twice for each share: once
for the preview in its own dialog and once when you click **Share**. To avoid a
second question, the picker answers **share-frame area** by itself for 90 seconds
after you chose it, but only to the same app. Any other app sees the dialog. Set
`SHARE_FRAME_REMEMBER_SECONDS=0` to turn this off.

## Command line

| Command | What it does |
|---|---|
| `share-frame` | Toggle the frame on/off (same as the launcher entry) |
| `share-frame pick` | Draw the region with `slurp`, save it, show the frame |
| `share-frame edit` | Make the frame interactive: drag to move, drag edges/corners to resize |
| `share-frame lock` | Save and go back to click-through |
| `share-frame reset` | Recenter on the monitor at 1280×720 (use if it is lost) |
| `share-frame show` / `hide` | Explicit show / hide |
| `share-frame status` | `locked shown`, `edit hidden`, `stopped`… |
| `share-frame quit` | Stop the daemon |
| `share-frame watch` | Auto-hide after a share of the frame area stops (see below) |

In edit mode: arrows move, `Shift`+arrows resize, hold `Alt` for 10px steps,
`Enter` saves and locks, `Esc` cancels.

### Handle and grips (locked mode)

Even when locked, the frame has a few live spots, all **outside** the shared area:

- **Move handle** (four-way arrow, flush outside the top-right corner): drag to move.
- **Corner grips** (other three corners): hover shows a resize cursor, drag to resize.
- **Border strips**: drag to resize that edge.

Everything else, including the whole interior, passes clicks through. The frame
always stays on the monitor. It is saved to the config when you let go. If a saved
position is off-screen, it is recentered on startup.

> The frame cannot be focused with Hyprland window shortcuts (it is a layer-shell
> overlay, not a window). Why: see [docs/SPEC.md](docs/SPEC.md#focus).

## Keybindings (optional)

Omarchy 4 (Lua config), in `~/.config/hypr/bindings.lua`:

```lua
o.bind("SUPER + SHIFT + F", "Share frame", "share-frame")
o.bind("SUPER + SHIFT + ALT + F", "Share frame pick", "share-frame pick")
o.bind("SUPER + CTRL + F", "Share frame edit", "share-frame edit")
```

Older Omarchy (`hyprland.conf` syntax):

```ini
bind = SUPER SHIFT, F, exec, share-frame
bind = SUPER SHIFT ALT, F, exec, share-frame pick
bind = SUPER CTRL, F, exec, share-frame edit
```

The frame is a layer-shell surface, so it is on every workspace already.

## Auto-show and auto-hide while sharing

The frame appears only when you choose **share-frame area** in the share dialog. It hides
1 second after the last share stops. Other shares (a window, a full screen, a recording)
do not show the frame, and do not hide a frame you showed yourself.
The Omarchy plugin starts this watcher for you. Without the plugin, start
`share-frame watch` with your session (Omarchy 4: `o.launch_on_start("share-frame watch")`
in `~/.config/hypr/autostart.lua`; older: `exec-once = share-frame watch`).

While you share the frame area, it checks PipeWire every second for the screencast stream
of the share. The frame hides when the stream is gone. At other times it only checks that
a marker file exists, which costs almost nothing. Teams opens short preview streams before
the real one, so the delay stops the frame from flickering.
Change the delay with `hide_delay` in the config (whole seconds; the watcher reads it at
each stop). The environment variable `SHARE_FRAME_HIDE_DELAY` overrides it.

Known limits of the auto-hide:

- If the gap between Teams' preview stream and the real stream is longer than `hide_delay`,
  the frame hides too early. Raise `hide_delay` (for example to 3).
- The watcher cannot tell which share a stream belongs to. If you record the screen during
  the share, the frame stays until that stream also ends.
- If the share never starts after you choose **share-frame area**, the frame stays shown.
  Run `share-frame hide` to hide it.

## Config

`~/.config/share-frame/config` (written by `pick`/`edit`, safe to edit by hand, then run `share-frame reload`):

```ini
monitor = desc:Dell Inc. Dell U4919DW 74RZWP2   # stable monitor identity (see below)
x = 200             # shared rectangle, monitor-local logical pixels
y = 300
width = 1920
height = 1080
color = #89b4fa     # any CSS color
border = 4          # px, drawn outside the rectangle
opacity = 1.0
hide_delay = 1      # seconds the frame stays after the last share stops
```

### Monitor

`monitor` says which screen the frame belongs to. Two forms work:

- **Description (recommended):** `monitor = desc:<description>`, using the `description`
  from `hyprctl monitors -j` (make, model and serial), for example
  `desc:Dell Inc. Dell U4919DW 74RZWP2`. The description stays the same when the cable
  moves to another port, so `DP-1` becoming `DP-2` does not break the share.
- **Connector name:** `monitor = DP-2` is still supported. It breaks if that connector
  is no longer connected.

`share-frame pick` saves the description form.

Before drawing the frame or sending the region to the share portal, share-frame looks up
the saved monitor among the enabled monitors. It tries, in order:

1. the connector name, if the saved value is one and it is connected;
2. the description (with or without the `desc:` prefix);
3. the focused monitor;
4. the first enabled monitor.

The region is clamped so it fits inside the chosen monitor. A monitor that is not
connected is never sent to the portal. Each fallback is logged to stderr, for example
`share-frame: saved monitor 'DP-1' not found; using focused monitor DP-2`.

The daemon also listens on Hyprland's event socket
(`$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/.socket2.sock`). When a monitor is
plugged in or unplugged (`monitoradded`, `monitoraddedv2`, `monitorremoved`), it looks up
the monitor again and redraws the frame.

## Troubleshooting

- **The share never starts after you choose the frame.** Restart the portal:
  `systemctl --user restart xdg-desktop-portal-hyprland`. Make sure you run version 1.0.0 or newer.
- **Teams or Chromium never accepts the share and asks again.** Chromium may fail to
  import the portal's DMA-BUF frames (`EGL_BAD_MATCH` in its log). Make the portal send
  plain memory buffers: add `force_shm = true` inside `screencopy { … }` in
  `~/.config/hypr/xdph.conf`, then run `systemctl --user restart xdg-desktop-portal-hyprland`.
  This uses a little more CPU.
- **The dialog does not appear.** Check that `~/.config/hypr/xdph.conf` has
  `custom_picker_binary = ~/.local/bin/share-frame-picker`. Run `~/.config/omarchy/plugins/io.github.daniell0gda.share-frame/install.sh --register-portal` to repair it.
- **The frame is lost.** Run `share-frame reset`.

## Development

```sh
python3 tests/test_geometry.py
omarchy plugin validate .
```

## License

MIT
