# Security and privacy

This independent local-control project is intended only for cameras you own or have permission to administer. The supported native RTSP listeners do not authenticate clients. Put the device on an isolated trusted network, block internet access, do not forward ports, and restrict local access to authorized clients. No cloud account or third-party bridge is needed for the verified local streams. The project is not a full security audit of the closed vendor firmware.

The stock boot AP-config rewrite happens before the compatibility guard. Keep original backups privately. Station credentials are kept in a private `camera.conf` on the SD and applied in RAM; the vendor's initial AP marker is a separate private configuration. Protect the removable card physically. Do not share private marker, camera.conf, original or patched vendor app, dumps, logs with IP/MAC addresses, serials, keys or other identifying device values. Use redacted error codes and compatibility hashes when reporting bugs. Do not bypass checks or apply patches from a different camera. Do not publish raw backups or proprietary firmware.

Use a normal issue with sanitized details to report non-sensitive bugs. For a security-sensitive issue, use the repository's private vulnerability reporting feature if available, or ask the maintainer for a private channel without disclosing details publicly.
