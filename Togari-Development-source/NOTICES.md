# Credits and distribution scope

These files were collected from the Togari development workspace. Their presence there does not establish who wrote them or who owns the rights. No collection-wide or downstream license has been selected. Keep existing notices with their sources.

## Touch and keyboard

The gesture design drew on the UBports device guide and the Ubuntu Phone gesture patterns, credited in the [touch interface notes](../touch-ui.md). The helpers use interfaces from GTK, X11, XTest, Xfce, PulseAudio and Onboard. The styles name system fonts and use installed desktop resources. No font, icon set, theme or desktop package is included.

The Onboard launcher reviewed for the project credits Martin Böhme (2007), Chris Jones (2009) and marmuta (2012) under GPL version 3 or later. The 1 January 2027 UTC revision of the toggle invokes the installed launcher directly on a cold start. The launcher and the earlier Python wrapper are both excluded. The revised behavior has not been tested.

The 1 January 2027 UTC shell adaptation replaces the earlier icon module with lookups of installed resources and text fallbacks. It includes no artwork from that module. The launch, shortcut and mixer helpers come from the earlier touch snapshot. The earlier test results do not cover this combination.

## Video and measurement tools

The Firefox ESR launcher, FFmpeg configuration and Linux performance probes describe a particular Togari setup. Firefox, FFmpeg, Linux, Zig, Adreno and Venus components are external dependencies. No third-party codec, kernel source delta, browser, compiler, binary library or package is distributed here.

The source selection does not grant rights to separately obtained software, artwork or firmware. Distributing a combined system would require a separate assessment of the exact components, applicable notices, corresponding source and any library replacement or relinking requirements.
