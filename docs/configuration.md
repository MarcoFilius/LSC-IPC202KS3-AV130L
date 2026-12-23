# `camera.conf` reference

Edit the **generated** private file. The source template is [camera.conf.example](../sd/control/camera.conf.example). Plain text LF or CRLF, exact case, one occurrence of each section/key, full-line `#` or `;` comments, no inline comments. Reboot after every change. The public template explicitly requests AAC and UTC; the parser's Wi-Fi-only diagnostic fallback defaults to audio off, Madrid, NTP off. This preserves the previously tested fallback rather than silently ignoring explicit media/time settings.

## Wi-Fi and time

| Section/key | Values and notes |
|---|---|
| `[wifi] mode` | `sd` only; station credentials are applied in RAM every boot |
| `ssid` | 1–32 ASCII letters/digits or `_ . @ + -`; first character letter/digit/underscore |
| `password` | 8–63 ASCII letters/digits or `_ . @ + -`; no quotes, whitespace or shell metacharacters |
| `[time] ntp_server` | `off` or actual private IPv4 address in RFC1918 ranges; no DNS/public/WAN fallback; allow UDP/123; retry and resync every six hours |
| `timezone` | `UTC`, `Europe/Madrid`, or supported POSIX TZ string. UTC example; Madrid CET/CEST verified. Arbitrary region names not supported. |

Example `[time]`: `ntp_server=192.168.1.1` (example only, substitute your LAN NTP host) and `timezone=UTC`. The system clock is UTC; native formatter uses local time with RAM `/etc/TZ`. Long-term resync and custom timezones have not been comprehensively tested.

## Main and sub streams

| Key | Main | Sub |
|---|---|---|
| `enabled` | Always enabled | `0` or `1` (default 1) |
| `resolution` | `2304x1296`, `1920x1080`, `1280x720` | `640x360`, `320x240`, `320x192` |
| `codec` | `h264` or candidate `h265` | `h264` or candidate `h265` |
| `fps` | 5–15 (default 15) | 5–15 (default 15) |
| `gop` | 5–120 (default 30) | 5–120 (default 30) |
| `bitrate`, `max_bitrate` | 64–2048 kbps (default 1536) | 64–1024 kbps (default 512) |
| `rate_control` | `avbr` (stock), `cbr`, `vbr` | `avbr` (stock), `cbr`, `vbr` |

Set max bitrate at least equal to target; for CBR set them equal. If `max_bitrate` is omitted, the parser uses the target. Native H.264 profiles at stock values are hardware verified for playback. Other combinations are only validated input ranges, not guarantees. Inspect decoded stream information; test one change at a time.

## Image and audio

- `sensor_inverted=0|1` (stock 1); `night_mode=ir` only (compatibility key, no white lamp on this board); `day_night=auto|day|night`; `status_led=stock|off` (one-time LED request; stock firmware may override it); `anti_flicker=stock|50|60` Hz; `brightness`, `contrast`, `sharpness=stock|0..100` (50 native neutral). `stock` preserves native defaults. Forced modes, image changes and alternate encoder settings remain candidate controls. No arbitrary GPIO or hardware exposure controls.
- `[audio] rtsp_enabled=1` (native AAC on both; listening verified) or `0` (video-only, verified). `mic_volume`, `speaker_volume=stock|0..10`; requests are native one-shot changes, not guarantees of gain/mute. Video-only does not guarantee that the hardware microphone is disabled. Talkback is not implemented.
- `[osd] enabled=0|1`, `date_format=ymd|dmy|mdy`, `time_format=24h|12h`. Enabled stock OSD with correct time verified; other formats/disable options need individual hardware testing.
- `[onvif] enabled=0` is a placeholder for cross-project configuration consistency. `enabled=1` is deliberately rejected. No third-party ONVIF bridge is shipped.

User settings and device-specific logs are private. Use only on an isolated trusted LAN, no WAN or port forwarding; direct RTSP is unauthenticated.
