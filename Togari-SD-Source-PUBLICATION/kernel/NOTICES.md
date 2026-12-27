# Linux patch notices and dated changes

Keep this file with [0001-6.13.2.patch](0001-6.13.2.patch) and [0002-SD-additions.patch](0002-SD-additions.patch). The editable patches retain all original hunks, identifiers and module declarations from the reviewed project snapshot. Base-file headers outside the hunks are reproduced below. Preserve them in the applied sources.

## Scope and terms

The base is msm8974-mainline/linux v6.13.2-msm8974, recorded revision `c511d0e4f5fdfade0a310474dbea25af43aaa87b`. The exact archive digest is in [the input pins](../locks/input-pins.sha256). The kernel's [COPYING](COPYING), [GNU General Public License version 2](LICENSES/preferred/GPL-2.0) and [Linux syscall exception](LICENSES/exceptions/Linux-syscall-note) are unchanged copies from that archive. The license-rules documentation referenced by COPYING resides in the full upstream tree.

Keep the GPL-covered modifications under the applicable kernel terms. The kernel guide in the GPL file identifies the legacy `GPL-2.0` tag as version 2 only. The syscall exception has the scope stated in its text. These documents concern Linux and its covered changes. They do not set terms for unrelated files or establish that any binary meets the conditions for distribution.

## Project Togari changes

Dates below are UTC dates evidenced by the local patch artifacts. They describe the changes present by those dates. They do not establish individual authorship or exact edit times. Each path is relative to the upstream kernel root. Apply 0001 before 0002.

| Date | Patch | File | Change |
|---|---|---|---|
| 2026-12-25 | 0001 | `arch/arm/boot/dts/qcom/togari-touch.dtsi` | Configured touch power control, the I²C bus and the Maxim touchscreen. |
| 2026-12-25 | 0001 | `arch/arm/boot/dts/qcom/togari-display.dtsi` | Added panel reset, display supplies, backlight and DSI panel connection. |
| 2026-12-25 | 0001 | `arch/arm/boot/dts/qcom/qcom-msm8974-sony-xperia-rhine-togari.dts` | Included the touch and display fragments. |
| 2026-12-25 | 0001 | `drivers/input/touchscreen/max1187x.c` | Corrected GPIO indexing and error propagation, allowed resident firmware, guarded firmware updates and made the async initializer static. |
| 2026-12-25 | 0001 | `drivers/gpu/drm/panel/panel-sony-togari.c` | Added the Novatek panel driver, startup sequence selection, a display mode and power sequencing. The required private command header is excluded. |
| 2026-12-25 | 0001 | `drivers/gpu/drm/panel/Makefile` | Added the panel build entry. |
| 2026-12-25 | 0001 | `drivers/gpu/drm/msm/dsi/phy/dsi_phy_28nm.c` | Added selectable Togari timing and lane drive settings. |
| 2026-12-25 | 0001 | `drivers/gpu/drm/msm/dsi/dsi_host.c` | Added a Togari-specific option to force continuous high-speed clock operation. |
| 2026-12-25 | 0001 | `drivers/video/backlight/qcom-wled.c` | Corrected WLED3 brightness register spacing to two bytes per channel. |
| 2026-12-25 | 0002 | `drivers/iio/adc/qcom-spmi-iadc.c` | Changed sense readings to signed arithmetic and corrected the scaled current calculation with 64-bit division. |
| 2026-12-25 | 0002 | `arch/arm/boot/dts/qcom/qcom-msm8974-sony-xperia-rhine-togari.dts` | Restricted removable SD to one data line and 20 MHz, disabled 1.8 V and masked capabilities. |

On 2026-12-26 the source packaging retained all nine listed sections of the 25 December display and touch patch, omitting the generated command-header section. The SD patch was unchanged. The packaged patches and config match `Togari-source/kernel/` in local snapshot `2b092f0`. The 2026-12-27 source handoff added host verification and owner-input handling. This notice revision changes no kernel code, patch, configuration or build pin.

## Original notices

The seven existing files have the following upstream header notices. The Maxim driver carries its own GPLv2 and warranty statement. Module credits are also recorded by name. Keep the full author and license declarations intact in the upstream source. The patches leave these declarations in place.

### `arch/arm/boot/dts/qcom/qcom-msm8974-sony-xperia-rhine-togari.dts`

```text
// SPDX-License-Identifier: GPL-2.0
```

### `drivers/gpu/drm/msm/dsi/dsi_host.c`

```text
// SPDX-License-Identifier: GPL-2.0-only
/*
 * Copyright (c) 2015, The Linux Foundation. All rights reserved.
 */
```

### `drivers/gpu/drm/msm/dsi/phy/dsi_phy_28nm.c`

```text
// SPDX-License-Identifier: GPL-2.0-only
/*
 * Copyright (c) 2015, The Linux Foundation. All rights reserved.
 */
```

### `drivers/gpu/drm/panel/Makefile`

```text
# SPDX-License-Identifier: GPL-2.0
```

### `drivers/iio/adc/qcom-spmi-iadc.c`

```text
// SPDX-License-Identifier: GPL-2.0-only
/*
 * Copyright (c) 2012-2014, The Linux Foundation. All rights reserved.
 */
```

Module author — Ivan T. Ivanov. Module license — `GPL v2`.

### `drivers/input/touchscreen/max1187x.c`

```text
/* drivers/input/touchscreen/max1187x.c
 *
 * Copyright (c)2013 Maxim Integrated Products, Inc.
 * Copyright (C) 2013-2014 Sony Mobile Communications AB.
 *
 * Driver Version: 3.3.2.2
 * Release Date: October 29, 2013
 *
 * This software is licensed under the terms of the GNU General Public
 * License version 2, as published by the Free Software Foundation, and
 * may be copied, distributed, and modified under those terms.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 */
```

Module author — Maxim Integrated Products, Inc. Module license — `GPL v2`.

### `drivers/video/backlight/qcom-wled.c`

```text
// SPDX-License-Identifier: GPL-2.0-only
/* Copyright (c) 2015, Sony Mobile Communications, AB.
 */
```

Module license — `GPL v2`.

## Files introduced in 0001

- `arch/arm/boot/dts/qcom/togari-touch.dtsi` retains `// SPDX-License-Identifier: GPL-2.0`.
- `arch/arm/boot/dts/qcom/togari-display.dtsi` retains `// SPDX-License-Identifier: GPL-2.0`.
- `drivers/gpu/drm/panel/panel-sony-togari.c` retains `// SPDX-License-Identifier: GPL-2.0-only` and `MODULE_LICENSE("GPL");`.
