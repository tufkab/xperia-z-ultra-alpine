# Xperia Z Ultra owner prerequisites and rebuild gaps

**If your phone still runs stock Android, stop before changing storage.** This snapshot provides component build notes for an already prepared system. It has no complete installation procedure. The reported internal installation erased Android apps and user data, and restoring Android remains untested.

## Before you start

- **Check the model.** The reports cover one Xperia Z Ultra C6806 (Togari). Compatibility with other variants is unverified.
- **Plan for recovery.** Keep an independent backup and establish a recovery route for your own phone before considering changes. Read `recovery.md` for the limits of the reported tests. Inserting a microSD card alone cannot reproduce the earlier startup configuration.
- **Prepare a separate build environment.** The reference build used Alpine arm64 and Clang 19.1.7 to target ARMv7 with the msm8974-mainline Linux tag `v6.13.2-msm8974`. Use a disposable kernel checkout. The build needs compatible hardware inputs obtained independently, including a matching panel description.

## What you can study or build

Start with `setup.md` and `Togari-source/docs/build.md` for the base kernel, display, touch, audio and desktop helpers. For accelerated Xorg, read `Togari-Adreno-source/README.md`. The kernel, device tree and all modules must be rebuilt together. Matching version strings alone cannot establish compatibility.

## Where the instructions stop

| Goal | What a reader still needs |
| --- | --- |
| Reach a temporary Linux desktop | A boot packaging guide, initial RAM filesystem recipe, hardware input checks and a tested temporary startup procedure. |
| Start Alpine on internal storage | A verified storage preparation and recovery procedure, an ARMv7 package manifest, root filesystem construction and startup instructions, and service permissions and ordering. |
| Use the later desktop features | The [Wi-Fi selector](wifi-selector.md) needs its application and service integration. The main Xperia Codex chat recorded a [Venus playback](venus-trial.md) pass after reboot on the test phone. The build and startup recipe is missing. Camera preview also lacks a public build recipe. |
| Reproduce the later browser tests | [PRIME](prime-video.md) requires matching kernel import support, decoder modules, a browser-specific FFmpeg build, a dedicated profile and power management. [Krait scaling](krait-scaling.md) also depends on hardware checks and an external module. |
| Reproduce the touch session | [Togari Touch](touch-ui.md) assumes a configured Xfce session, an input helper, Onboard, rotation support and compatible desktop settings. A clean login and settings restore still need independent verification. |

The complete sequence has yet to be verified from a clean checkout. Treat the reported results as checkpoints for individual configurations.
