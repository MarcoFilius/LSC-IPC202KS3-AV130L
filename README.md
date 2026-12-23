# LSC Smart Connect IPC202KS3 AV130L — local camera

Native, cloud-independent RTSP for the **2K dual-band LSC Smart Connect Outdoor IP Camera** using a removable microSD card and the camera's own firmware. No replacement firmware, third-party video server or cloud account is required for the tested local streaming setup.

<img src="docs/images/box-front.jpg" alt="Cropped front of the LSC Smart Connect 2K dual-band outdoor IP camera retail box" width="420">

**Release:** `v0.3.0-rc1` · **One hardware sample verified** · [MIT](LICENSE)

> **Exact variant only:** `HT_IPC202KS3_GMJ_TUYA_AK3918AV130L`, firmware `6.2023.79.159`. A visually similar IPC202KS3 with an EV330 or another SoC is not compatible. The box is a visual aid, not a firmware identity test.

## TL;DR — quick start

1. **Use your own compatible camera.** Keep it on an isolated local network. Block WAN access and port forwarding. Verify the bundle/version against [compatibility](docs/compatibility.md) before proceeding; if you cannot identify the device, stop.
2. Download/extract this repository, then stage the private SD files with Python 3 (run from the repository root):

   ```sh
   python3 tools/prepare_sd.py control --private-dir ../lsc-av130-private --ack-ap-rewrite
   ```

   Windows: `py -3 tools\prepare_sd.py control --private-dir ../lsc-av130-private --ack-ap-rewrite`. Read the AP marker warning below first. The tool creates a unique private marker, not a shared password. If you have an original AP config backed up from this same camera, you can optionally supply `--original-ap-config PATH` on first preparation.
3. Edit `../lsc-av130-private/control-SD/camera.conf`. Set `[wifi]` SSID and password; set `[time] ntp_server` to your own private LAN NTP host and `timezone` as needed. Do not copy the repository's raw `sd/control` folder directly.
4. Power off. Back up the SD card, then copy the **contents** of `control-SD/` to the clean root of a FAT32 microSD card. The `hostapd` and `_ht_ap_mode.conf` files must be alongside `camera.conf`. **A plain 16 GB FAT32 card worked in our test; a different FAT32 card showed a write marker but did not reliably run the hook.** If the hook doesn't run, try another card before changing the firmware. See [SD troubleshooting](docs/installation.md).
5. Boot the camera; find its new DHCP lease on your router. Keep WAN blocked. In VLC, Frigate or your NVR, use:

   ```text
   rtsp://CAMERA_IP:554/main_ch
   rtsp://CAMERA_IP:8554/sub_ch
   ```

   Use your actual camera IP. For direct RTSP there is no authentication in this native implementation. **Never expose these URLs to untrusted networks.**
6. Let it run for five minutes. Confirm both streams, AAC sound and the time overlay. Power off before removing the card. `LOCAL_BOOT.TXT` records diagnostic status; redact your LAN IPs, time information and other device details before sharing it.

### Important: stock AP configuration rewrite

The vendor's boot scripts copy `_ht_ap_mode.conf` to persistent `/etc/config/hostapd.conf` **before the project hook runs its compatibility checks**. This changes the camera's own fallback/setup AP credentials if the marker is newly generated, not the LAN credentials passed in `camera.conf`. The project never flashes firmware or enrolls Wi-Fi persistently; it applies the station settings, hardware settings and timezone in RAM, and runs an SD-backed copy of the stock app. Removing the SD card reverts those runtime overlays, but cannot undo the vendor AP file copy. If this risk is unacceptable, do not insert this card. Prefer reusing an original backed-up AP file from the exact same camera. Do not share either the generated marker or your private Wi-Fi settings.

## What works

| Feature | Status on the tested AV130L |
|---|---|
| microSD boot hook | Verified |
| Native station Wi-Fi (RAM only) | Verified |
| H.264 main 2304×1296, 15 fps, 1536 kbps | Playback verified with these requested settings |
| H.264 sub 640×360, 15 fps, 512 kbps | Playback verified with these requested settings |
| AAC audio, both streams | Actual audio playback confirmed |
| Video-only mode | Verified |
| Local NTP and OSD (Madrid CET/CEST) | Verified on first sync; time correct in stream |
| One `camera.conf` and shared SD layout | Verified |
| Other supported resolution, codec, frame rate, bitrate, image and audio values | Candidate controls, not exhaustively hardware tested |
| Native ONVIF | Not available; service files absent, native support disabled |
| Persistent Wi-Fi enrollment | Not implemented here |

The hardware-verified private v0.3 uses the same native patches as this release. The public per-device AP marker preparation/whitelist, replacing a fixed private marker hash, has been tested on the host but **not yet cold-boot tested on AV130L**. Treat this as a release candidate, not an assurance of compatibility with other firmware. Host tests and exact output hashes pass; see [release status](docs/release-status.md).

## Configuration and clients

- [Full `camera.conf` reference](docs/configuration.md)
- [Installation, SD troubleshooting and rollback](docs/installation.md)
- [Firmware compatibility and verification](docs/compatibility.md)
- [VLC and Frigate example](docs/clients.md)
- [Technical notes](docs/native-patch-notes.md)
- [Release and test status](docs/release-status.md)

The SD structure is consistent with the earlier IPC202KS3 project, but the firmware, hashes, patch offsets and RTSP paths **are model-specific**.

## Development

```sh
python3 -m unittest discover -s tests -v
```

Optional: run `python3 tools/verify_patches.py /path/to/your/private/anyka_ipc --hardware-template /path/to/your/private/_ht_hw_settings.ini`. It checks derived hashes without writing an application binary. No vendor images are shipped.

## License and credits

Original project scripts, patch-generation logic, patch material authored for this project and documentation are MIT-licensed. Vendor firmware/executable, third-party trademarks and retail product artwork are not licensed by this project and remain their respective owners' property. The box photographs are included to identify the product; backgrounds have been cropped and a QR code obscured. This is an independent, unofficial project. Use only on equipment you own or are authorized to administer. See [SECURITY.md](SECURITY.md).
