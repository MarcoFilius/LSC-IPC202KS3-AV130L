# Installation and recovery

Use this only on your own verified AV130L camera. Keep the camera isolated from the internet. This release does not install firmware; the vendor AP marker copy is an exception to RAM-only operation and happens before our guard. Read the README warning.

## Prepare a card

- Use a separate **private staging directory** outside the repository. Run the command in the README. A new random fallback AP marker is created there on the first preparation, then reused. If you have the camera's own original AP configuration, supply it on the first preparation for byte-for-byte copying. The original must have the supported AP directives; the preparation tool rejects other formats rather than normalizing them. Never use a donor camera's credentials.
- Edit the generated `camera.conf` only. Do not publish it, its marker, or the generated private folder. No vendor firmware file is necessary on the SD card.
- Back up your card, identify it carefully, and use a supported FAT32 microSD. Do not format a drive you haven't checked. Use a clean root, with at least 10 MB available for the app cache and diagnostics. Do not use exFAT/NTFS, factory flags such as `_ak39_factory.ini`, stock log triggers (`_ht_get_log.conf`), firmware update files, or another camera's patch set.
- Copy the contents of `control-SD/`, not the containing directory or the repository. Use plain text filenames and LF script endings. Windows: turn on filename extensions to avoid `hostapd.txt` or `camera.conf.txt`. Power off before inserting or removing the SD.

The generated root:

```text
SD root/
  _ht_ap_mode.conf      private, generated or original same-device marker
  hostapd              guarded stock boot entry
  camera.conf          sole user settings file
  ap-marker.awk        structure validator
  config.awk           settings parser
  hardware.awk         RAM hardware-template transformation
  rtsp-local.patch     model-specific native control stub
  rtsp-main.patch      model-specific native app handoff
  enroll-*.patch       temporary RAM-only Wi-Fi helper patches
  wifi-config.awk      Wi-Fi-only diagnostic fallback
  control-defaults.txt fallback settings
  network-flag.awk     native Wi-Fi flag transformation
  LSC_LOCAL_WORK/      generated on boot: hash-checked app copy (private)
  LOCAL_BOOT.TXT       generated boot report (private)
```

## Special SD card issue encountered

An early card was formatted FAT32 and the camera created a small `.rw` file, which showed that it could mount/write the card. **That did not prove the boot hook had executed.** Hook attempts on that card were unsuccessful. A smaller, generic **16 GB** FAT32 microSD card did work during development. The root cause was not conclusively determined; it could be card/controller/partition compatibility, preparation or timing, not necessarily capacity itself. We do not claim that all larger cards fail or that a specific brand is required.

If no `LOCAL_BOOT.TXT` is created:

1. Power off, confirm FAT32 (not exFAT), check readable files and root paths, and ensure the card is backed up. A `.rw` marker alone is not evidence the hook ran.
2. Check both `_ht_ap_mode.conf` and extensionless `hostapd`, and the remainder of the generated file set. Do not use a raw clone of `sd/control/` without preparation.
3. Try another known-good small card (the 16 GB card is the known working example). Check the card and adapter, avoid interrupted removal, and try a fresh FAT32 partition if appropriate after backing up.
4. If the hook ran, read `RESULT` and `REASON` from the generated log. A wrong firmware, mount, hash or config causes a deliberate pause, not necessarily a brick. Use the complete config template without duplicate sections; `camera.conf` must not exceed 4096 bytes.

## Verification

Wait up to five minutes for the observer report. Expected `BUILD_MATCH=1`, `ANYKA_MATCH=1`, `AP_MARKER_VALID=1`, `CONFIG_PARSER=full`, `NATIVE_CREDENTIAL_ROUNDTRIP=1`, `HARDWARE_CONFIG_OVERLAY=tmpfs`, `APPLICATION_OVERLAY=vfat`, `PATCHED_APPLICATION_VERIFIED=1`. For both RTSP listeners with AAC requested, expect corresponding listening indicators (`TCP_554=1`, `TCP_8554=1`, `RTSP_START_CODES=0000`). Video-only expects `0070` for both enabled streams. The result `LISTENERS_READY` is not proof of actual playback; test VLC and sound. `NTP_STATE=CLOCK_VALID` indicates successful local NTP into a plausible year; verify actual time in the stream. `HW_MATCH=1` verifies configuration readback, not decoded resolution/bitrate quality.

If the on-screen clock starts in 2000, wait for the local NTP query and check your configured NTP IP and UDP/123 firewall rule. If NTP is `off`, the timestamp need not be correct after cold boot. Check that timezone matches your location; UTC is the public example, Madrid uses the documented CET/CEST rule.

## Rollback

If a guard stops boot, power off before removing the card. Restore the last known-working set of SD files or boot without the card for stock behavior; Wi-Fi settings are not persistently enrolled by this package. Removing the card cannot undo the stock AP configuration file copy. Restore an original AP file only if you have the exact same camera's private backup and understand the vendor procedure; no raw flash restore is included. Do not factory-reset or write a donor firmware image to diagnose a missing hook. Keep all private data backed up. If the public packaging is not yet verified on your device, retain your working private v0.3 separately.
