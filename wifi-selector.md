# Choosing a Wi-Fi network in Xfce

The 26 December 2026 report describes a graphical Wi-Fi selector on the Xperia Z Ultra's **installed Alpine desktop**. It records a successful join from the phone and a default route over Wi-Fi. The startup check that passed in the main Xperia Codex chat includes a check for the selector's socket. Opening the panel control and joining a network after reboot still need confirmation.

## If the selector is already installed

1. Tap the Wi-Fi symbol beside the volume control or open **Togari → Wi-Fi**.
2. Tap **Scan** to refresh the list.
3. Select a WPA2 Personal network, complete the prompt on the phone and tap **Connect**.
4. Open **Saved** to reconnect, update a connection or forget a network.

The reported interface keeps open-network connections for the session only. It does not support WPA3-only or enterprise connections.

## What was tested

The on-phone join was a live test. Separate local tests simulated failed joins, duplicate entries and forgetting a network. Those simulations do not establish how every failure looks on the phone.

Earlier tests of the underlying Wi-Fi service demonstrated a 2.4 GHz connection and automatic association after reboot. The phone detected 5 GHz networks, but a 5 GHz connection remains unverified. The earlier reboot test did not check the later graphical selector.

## What is missing from the public source

The GTK interface talks to a local service over a restricted Unix socket. It relies on the existing wpa_supplicant and DHCP services. The public base bundle includes Wi-Fi service examples. To recreate the panel control, a reader still needs the selector application and its local service, package requirements, socket permissions, launcher placement and startup instructions.

A fresh installation should be checked for both a working panel control and a successful connection after reboot. See [Owner prerequisites and rebuild gaps](owner-prerequisites.md).

For dependencies, assumptions and open checks, see [Wi-Fi selector integration](wifi-selector-integration.md).
