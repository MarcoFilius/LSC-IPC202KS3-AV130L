# Compatibility and build identity

One LSC Smart Connect Outdoor IP Camera retail box, marked 2K and dual-band 2.4/5 GHz Wi-Fi. Both hardware bands are printed on packaging; the local networking implementation is verified on one test access point, not exhaustively on both bands. **The retail box is not a sufficient compatibility check.**

![Front of box](images/box-front.jpg)

[Side of box](images/box-side.jpg) · [Bottom of box](images/box-bottom.jpg). The latter two photographs are blurred; they are not evidence of a particular SKU number. A QR code was obscured. Backgrounds and metadata removed.

| Field | Verified value |
|---|---|
| Bundle `/usr/share/BUNDLE` | `HT_IPC202KS3_GMJ_TUYA_AK3918AV130L` |
| Version `/usr/share/VERSION` | `6.2023.79.159` |
| Original `/usr/bin/anyka_ipc` length | 5,949,328 bytes |
| SHA-256, original app | `156277b80af645f1c611e8edcdf9855db76800f6b2b46c3524bb1c0e123eb68f` |
| SHA-256, stock hardware template | `04d25fc3d39edeac861d0b5a494e8ad97a14025331dc8e976ca6ed5230524adc` |
| SHA-256, RAM helper | `2d41ee8a71217e69571340234428c676da9676e9e2510a297ed5b52ec42de2d9` |
| SHA-256, SD-backed patched media app | `44dfc0f88a1e03ab93caf47430db93dd4bb2308c33e62f934a7435d737ace4e4` |

A complete 8 MiB backup was obtained from the owner test device, verified via repeated on-device reads after the initial programmer clip was unreliable. It is intentionally not distributed. Keep your own device's backup private. No raw image or vendor binary is needed by the SD preparation tool. If you have your own privately extracted original app and hardware template, the offline `tools/verify_patches.py` checks hashes and candidate reconstruction without writing files.

No EV330/GMI bundle, other software version or other SoC is supported. Stock vendor AP copying occurs before the hook, so the guard cannot protect against that copy on an unidentified device. If you're unsure, do not insert the SD hook; determine identity from your own device before proceeding. Never bypass hash checks or use patched binary output from another camera.
