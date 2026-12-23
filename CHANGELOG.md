# Changelog

## v0.3.0-rc1

- GitHub-ready public source packaging of the tested private v0.3 baseline, with MIT license, cropped box photos and privacy-safe documentation.
- Replaced fixed private AP-marker hash with a checked stock-structure validator and private staging tool. Public boot path still needs hardware confirmation.
- Native H.264 dual RTSP and AAC audio, NTP, OSD and Wi-Fi functionality preserved; no vendor binaries or logs distributed.
- One `camera.conf` template, host tests, hash verification, and SD card troubleshooting.

## Private v0.3

- Renamed SD files/cache to align with companion camera project; complete configuration file.
- Hardware verified both H.264 streams, audible native AAC, NTP and correct local timestamp.

## Private v0.2

- Fixed config parsing with portable BusyBox awk style and diagnostic Wi-Fi-only fallback.
- Verified both video-only RTSP streams and local time sync.

## Private v0.1

- Root SD hook, RAM-only local station Wi-Fi, native single RTSP stream; first combined-control parser failed on target.
