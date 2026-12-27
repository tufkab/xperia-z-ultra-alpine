# Togari Touch for Xfce

Togari Touch adds a launcher, a window switcher and edge gestures to the existing X11 desktop. Xfce and xfwm4 still manage the session. The MAX1187X input helper still provides a single pointer. The display stays at 1920 × 1080 in landscape and 1080 × 1920 in portrait. The default text setting rises from 154 to 231 DPI. Fixed-size applications may scale differently.

## Gestures on the configured desktop

| Start | Action |
| --- | --- |
| Left edge | Swipe inward a short distance for up to six pinned apps or farther for the searchable app grid. Hold a tile to change its pinned state. |
| Right edge | Swipe inward to return to the previous app or farther to open Windows. Swipe a card up to request a normal close. A vertical swipe along this edge sends wheel steps. |
| Top edge or clock | Open quick settings for sound, rotation, text size and desktop shortcuts. |
| Bottom edge | Swipe up for Onboard. Use the keyboard button to hide it when docked. |

The edge windows are 36 pixels wide. With Onboard docked, the bottom strip disappears and the side strips stop above the keyboard. A session wrapper changes the long-press behavior of Space so it commits once on release. An already running Onboard instance may still use its previous behavior. The system package stays intact.

The app grid distinguishes the [accelerated browser, local player and classic profile](prime-video.md). **Classic desktop** asks the settings helper to restore saved values and clears the marker used for automatic startup. The registered shortcuts can remain. This is a mode switch, not a full uninstall.

## Evidence and limits

The project recorded a per-user installation with application and autostart entries. The final on-device list of twelve file hashes agrees with the local runtime sources. Earlier sessions showed the grid, dock, window switcher, quick panel and both orientations. An automatic-start check recognized an existing process. A clean login after the final keyboard changes remains unverified.

Earlier simulated taps near the dock could insert many spaces, and some longer presses then inserted none. After restarting with the wrapper, eight portrait presses from 0.07 to 1.1 seconds each produced one space. In landscape, four groups of ten taps and one held press produced 41 spaces with no stuck key. These were synthetic X11 events. Physical swipes, other layouts and interaction with applications still need testing. A separate isolated PulseAudio test exercised level and mute without changing the original output. It does not establish speaker quality.

## Integration limits

The shell assumes GTK 3, Python with PyGObject and Wnck, X11 and XTest, Xfce and xfconf, GSettings, a session bus, Onboard, PulseAudio tools and existing launchers, rotation and power helpers. The keyboard adjustment depends on Onboard internals. The settings helper assumes particular panel and clock plugin numbers, theme and docking keys. It saves previous values on first use and may link a GTK stylesheet if one is absent. Review those assumptions before adapting it to another desktop. Test restoration with existing custom styles and shortcuts in a disposable session.

The original guide credits the [UBports device guide](https://ubports.com/guides/post-installation) and [Ubuntu Phone gesture patterns](https://phone.docs.ubuntu.com/en/apps/design/patterns/gestures) for interaction ideas. The shell runs on Alpine Xfce. No Ubuntu Touch distribution or Onboard package is bundled.
