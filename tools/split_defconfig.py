#!/usr/bin/env python3
# Split a savedefconfig-form defconfig into a common SoC defconfig and a board fragment,
# using the category layout of LineageOS s5e8825 device fragments (a53x.config, gta4xls.config).
# usage: split_defconfig.py <savedefconfig> <common_out> <fragment_out>
import re, sys
CATS = [
 ('Battery',     r'^(BATTERY_|SEC_BATTERY|DIRECT_CHARGING|STEP_CHARGING|TABLET_MODEL|WIRELESS_CHARG)'),
 ('Camera',      r'^CAMERA_(CIS|ACT|EEPROM|OTPROM|FLASH|AAV|STX|OIS)'),
 ('Charger',     r'^(CHARGER_|SM5714_|SM5440)'),
 ('Fingerprint', r'FINGERPRINT'),
 ('Fuelgauge',   r'^FUELGAUGE_'),
 ('Input',       r'(^|_)HALL(_|$)'),
 ('Keyboard',    r'POGO'),
 ('MFD',         r'^MFD_SM5714'),
 ('MUIC',        r'^MUIC_'),
 ('NFC',         r'^(NFC|SEC_NFC|SAMSUNG_NFC|ESE_|NFC_)'),
 ('PDIC',        r'^PDIC_'),
 ('Panel',       r'^(USDM_|MCD_PANEL|PANEL_|SEC_PANEL_NOTIFIER|EXYNOS_DECON_LCD)'),
 ('Project',     r'_PROJECT$'),
 ('Sensors',     r'^SENSORS_(A96T396|SX9|ISG)'),
 ('Sound',       r'^SND_SOC_(CS35L45|CIRRUS|DBMD|SAMSUNG_EXYNOS8835|WM_ADSP)'),
 ('Touchscreen', r'^(TOUCHSCREEN_|EPEN_)'),
 ('Vibrator',    r'VIBRATOR'),
]
src, common_out, frag_out = sys.argv[1:4]
common, frag = [], {c: [] for c, _ in CATS}
for line in open(src):
    m = re.match(r'^(?:# )?CONFIG_([A-Za-z0-9_]+)[= ]', line)
    cat = None
    if m:
        for c, rx in CATS:
            if re.search(rx, m.group(1)): cat = c; break
    (frag[cat] if cat else common).append(line)
open(common_out, 'w').writelines(common)
with open(frag_out, 'w') as f:
    f.write('# SPDX-License-Identifier: GPL-2.0\n')
    for c, _ in CATS:
        if frag[c]: f.write(f'\n# {c}\n'); f.writelines(sorted(frag[c]))
print(f'common: {len(common)} lines, fragment: {sum(map(len, frag.values()))} lines')
