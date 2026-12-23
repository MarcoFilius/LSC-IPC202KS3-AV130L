#!/usr/bin/env python3
"""Create a private SD staging folder. No network or raw disk access."""
import argparse
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXED = {
    'interface': 'wlan0', 'ctrl_interface': '/tmp/hostapd',
    'ignore_broadcast_ssid': '0', 'wmm_enabled': '1',
    'ht_capab': '[SHORT-GI-20]', 'macaddr_acl': '0', 'auth_algs': '1',
    'wpa_pairwise': 'TKIP CCMP', 'rsn_pairwise': 'CCMP',
    'channel': '1', 'hw_mode': 'g', 'ieee80211n': '1', 'wpa': '2', 'wpa_key_mgmt': 'WPA-PSK',
}
FILES = ('hostapd', 'ap-marker.awk', 'camera.conf.example', 'config.awk',
         'hardware.awk', 'rtsp-local.patch', 'rtsp-main.patch', 'enroll-main.patch',
         'enroll-path.patch', 'enroll-backup-path.patch', 'wifi-config.awk',
         'network-flag.awk', 'control-defaults.txt')


def validate_marker(data):
    if not data or len(data) > 1024 or b'\r' in data or b'\0' in data:
        raise ValueError('AP marker invalid size or line endings (LF required)')
    try:
        lines = data.decode('ascii').split('\n')
    except UnicodeError:
        raise ValueError('AP marker must be ASCII') from None
    if lines[-1] == '':
        lines.pop()
    parsed = {}
    for line in lines:
        k, sep, v = line.partition('=')
        if not sep or k in parsed:
            raise ValueError('AP marker has invalid or duplicate directive')
        parsed[k] = v
    if set(parsed) != set(FIXED) | {'ssid', 'wpa_passphrase'}:
        raise ValueError('AP marker keys do not match supported stock structure')
    if any(parsed[k] != v for k, v in FIXED.items()):
        raise ValueError('AP marker fixed directives do not match supported stock structure')
    if not re.fullmatch(r'[A-Za-z0-9_.@+-]{1,32}', parsed['ssid']):
        raise ValueError('AP marker SSID uses unsupported characters or length')
    if not re.fullmatch(r'[A-Za-z0-9_.@+-]{8,63}', parsed['wpa_passphrase']):
        raise ValueError('AP marker passphrase uses unsupported characters or length')
    return data


def generate_marker():
    data = dict(FIXED)
    data['ssid'] = 'LSC-local-' + secrets.token_hex(4)
    data['wpa_passphrase'] = secrets.token_hex(24)
    return validate_marker(('\n'.join(f'{k}={v}' for k, v in data.items()) + '\n').encode('ascii'))


def contained(a, b):
    return a == b or b in a.parents


def protect(path, mode):
    try:
        path.chmod(mode)
    except OSError:
        pass


def prepare(private, original=None):
    private = private.expanduser().resolve()
    if contained(private, ROOT) or contained(ROOT, private):
        raise ValueError('Choose a separate private folder outside the repo (not its parent)')
    stage = private / 'control-SD'
    marker = private / 'ap-marker.private.conf'
    if stage.exists() or stage.is_symlink():
        raise ValueError('control-SD already exists; move it aside manually and retain your backup')
    if marker.is_symlink():
        raise ValueError('Private marker must not be a symlink')
    if marker.exists():
        if original is not None:
            raise ValueError('Existing private marker is reused; do not replace it implicitly')
        data = validate_marker(marker.read_bytes())
    else:
        data = validate_marker(original.read_bytes()) if original is not None else generate_marker()
    source = ROOT / 'sd' / 'control'
    if {p.name for p in source.iterdir()} != set(FILES):
        raise ValueError('Unexpected public SD source files; use a clean release')
    if any(not (source/f).is_file() or (source/f).is_symlink() for f in FILES):
        raise ValueError('Unexpected SD source file type')
    private.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not marker.exists():
        with marker.open('xb') as f:
            f.write(data)
        protect(marker, 0o600)
    stage.mkdir(mode=0o700)
    # Never overwrite existing files; an interrupted staging can be moved aside.
    for n in FILES:
        target = stage / ('camera.conf' if n == 'camera.conf.example' else n)
        with target.open('xb') as f:
            f.write((source/n).read_bytes())
        protect(target, 0o700 if n == 'hostapd' else 0o600)
    with (stage/'_ht_ap_mode.conf').open('xb') as f:
        f.write(data)
    protect(stage/'_ht_ap_mode.conf', 0o600)
    return stage


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=['control'])
    p.add_argument('--private-dir', required=True, type=Path, help='Private staging folder outside the repo; not the SD card')
    p.add_argument('--ack-ap-rewrite', action='store_true', help='Acknowledge vendor copies AP config to persistent storage before our checks')
    p.add_argument('--original-ap-config', type=Path, help='Optional original marker from THIS camera only (first preparation)')
    a = p.parse_args()
    if not a.ack_ap_rewrite:
        p.error('Read the README AP rewrite warning before using --ack-ap-rewrite')
    try:
        stage = prepare(a.private_dir, a.original_ap_config)
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    print(f'Private staging folder: {stage}')
    print('Edit camera.conf there, then copy CONTENTS to a backed-up FAT32 SD root. Keep the staging folder private.')


if __name__ == '__main__':
    main()
