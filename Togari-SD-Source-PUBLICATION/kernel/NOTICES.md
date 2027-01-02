# Linux patch notices and dated changes

Keep this file with [0001-6.13.2.patch](0001-6.13.2.patch) and [0002-SD-additions.patch](0002-SD-additions.patch). The patches preserve the original code, identifiers, copyright notices and module declarations. They add comment lines or use existing blank lines for change notices. The upstream headers are reproduced below. Preserve them in the applied sources.

## Scope and terms

The base is msm8974-mainline/linux v6.13.2-msm8974, recorded revision `c511d0e4f5fdfade0a310474dbea25af43aaa87b`. The exact archive digest is in [the input pins](../locks/input-pins.sha256). The kernel's [COPYING](COPYING), [GNU General Public License version 2](LICENSES/preferred/GPL-2.0) and [Linux syscall exception](LICENSES/exceptions/Linux-syscall-note) are unchanged copies from that archive. The license-rules documentation referenced by COPYING resides in the full upstream tree.

Keep the GPL-covered modifications under the applicable kernel terms. The kernel guide in the GPL file identifies the legacy `GPL-2.0` tag as version 2 only. The syscall exception has the scope stated in its text. These documents concern Linux and its covered changes. They do not set terms for unrelated files or establish that any binary meets the conditions for distribution.

## Project Togari changes

Dates below are UTC dates evidenced by the local patch artifacts. They describe the changes present by those dates. They do not establish individual authorship or exact edit times. Each path is relative to the upstream kernel root.

**Use one verified revision. Apply 0001 before 0002.** Check the handoff against its independently authenticated [manifest](../MANIFEST.sha256) and verify the [kernel lock](../locks/kernel.sha256) before applying either patch. Combining 0001 from this revision with 0002 from `d2374ff` or a version that adds notices only to the preamble can succeed while omitting the 0002 notices in both the ADC driver and board DTS. The opposite mix can fail after changing source files. If either patch fails or the pair is uncertain, stop, verify the pair and start again with 0001 on a fresh extraction of the pinned archive.

| Patch evidence (UTC) | Patch | File | Change |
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

On 2026-12-26 the source packaging retained all nine listed sections of the 25 December display and touch patch, omitting the generated command-header section. The SD patch was unchanged. Those packaged patches and config matched `Togari-source/kernel/` in local snapshot `2b092f0`. The 2026-12-27 source handoff added host verification and owner-input handling. The earlier notice revision described in the handoff at `d2374ff` changed no kernel code, patch, configuration or build pin.

On 2027-01-01 both patches gained preambles and the ten affected files gained 11 dated comments. Later wording changes to the preambles and instructions left the applied files unchanged. The board DTS carries a separate notice for each patch. Each original patch date is the recorded modification date of the original local display/touch or SD patch. The table uses those dates. Individual edit dates, authors and rights holders for the changes remain unverified. Project Togari identifies the patch set. Existing credits identify the underlying sources.

Keep both patches with this record, COPYING, the full GPLv2 text and the syscall note linked above. The source comments survive application. The patch preambles and this record stay outside the applied tree.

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
