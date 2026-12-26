# How the Xfce Wi-Fi selector fits into Alpine

The Xperia project report describes a successful connection from the phone's Xfce panel. **All three selector source files below are unverified candidates.** Their names and intended roles match the development records. The exact versions used in the reported test have not been identified. This page describes how the pieces fit together and where a fresh installation would still need work.

## What the selector adds

| Candidate | Role |
| --- | --- |
| `ui.py` | Opens the GTK window, shows nearby and saved networks, and sends the user's selection to the local service. |
| `service.py` | Handles scan, join and forget requests. It talks to the running wireless supplicant and manages saved connections. |
| `wifi.desktop` | Opens the application as the desktop user. The tested layout also had a separate Xfce panel launcher. |

The base source bundle already includes three **service examples**. The new Python service depends on the functions they provide.

| Base example | Responsibility |
| --- | --- |
| `wifi-load` | Loads the matching kernel modules when needed and brings up the wireless interface. |
| `wifi-service` | Starts the wireless supplicant and hands address management to the DHCP monitor. |
| `wifi-dhcp` | Watches association and manages the DHCP client that requests an address. |

This distinction matters when diagnosing a failure. A working panel button proves the application can open. A successful connection also requires a responsive local service, radio support, wireless association and an assigned address.

## Desktop and service requirements

The application expects Python 3, PyGObject, GTK 3, Gio, GLib, Gdk and Pango. It uses the desktop icon theme for wireless status. Touch entry expects Onboard and a session D-Bus connection. The base bundle includes a keyboard helper example for the fallback. Xfce panel integration uses its launcher plugin and the xfconf settings tool.

The base examples expect compatible kernel modules, the usual Linux networking tools, wpa_supplicant with nl80211 support, wpa_cli and the udhcpc client with its address configuration hook. The selector expects the supplicant's local control interface and a compatible settings format. It can rewrite saved connections. Compatibility with an existing installation needs checking before use.

## Accounts and permissions

The window runs as the desktop user. The separate privileged service owns a local Unix socket with mode `0660`. The candidate assumes both desktop user ID 1000 and group ID 1000. It restricts socket access by group and checks the connecting user ID separately. Group membership by itself is insufficient.

On a different installation, the intended user and group must be identified before integrating the service. The launcher, service checks and keyboard helper must agree on the desktop session. The GUI should run without administrative privileges.

## What still needs verification

The development setup started the Python service after launching the base Wi-Fi service. That ordering does not guarantee that the radio or supplicant is ready. The panel layout also depended on an available launcher slot. A portable setup needs a startup recipe, readiness and retry behavior, and a way to add the launcher without overwriting existing controls.

The later startup check includes a check for the socket. Automatic wireless reconnection can also occur independently of the selector. A complete reboot test still needs to show that the panel opens, the service responds, the touch keyboard works, and a new connection obtains an address. Reconnect and forget behavior should be checked separately.

Before someone can repeat the setup from scratch, the project still needs a reviewed source release, confirmed redistribution terms, a versioned package list, installation locations and permissions, a safe way to initialize settings, and a clean rebuild followed by those desktop tests.
