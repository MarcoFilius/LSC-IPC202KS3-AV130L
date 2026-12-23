#!/usr/bin/env python3
"""Verify native patch inputs and expected output hashes without writing an app."""
import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SD = ROOT/'sd/control'
ORIG = '156277b80af645f1c611e8edcdf9855db76800f6b2b46c3524bb1c0e123eb68f'
HELPER = '2d41ee8a71217e69571340234428c676da9676e9e2510a297ed5b52ec42de2d9'
PATCHED = '44dfc0f88a1e03ab93caf47430db93dd4bb2308c33e62f934a7435d737ace4e4'
HW = '04d25fc3d39edeac861d0b5a494e8ad97a14025331dc8e976ca6ed5230524adc'

def sha(data): return hashlib.sha256(data).hexdigest()

def verify(app, hw=None):
    data = app.read_bytes()
    if sha(data) != ORIG: raise ValueError('Unsupported original anyka_ipc hash')
    if hw is not None and sha(hw.read_bytes()) != HW: raise ValueError('Unsupported hardware template hash')
    helper = bytearray(data)
    for name, pos, size in [('enroll-main.patch',918324,284),('enroll-path.patch',4190472,28),('enroll-backup-path.patch',4190500,32)]:
        p = (SD/name).read_bytes()
        if len(p) != size: raise ValueError('Unexpected patch length')
        helper[pos:pos+size] = p
    if sha(helper) != HELPER: raise ValueError('Native helper hash mismatch')
    media = bytearray(data)
    p=(SD/'rtsp-local.patch').read_bytes(); m=(SD/'rtsp-main.patch').read_bytes()
    if len(p) != 1040 or len(m) != 12: raise ValueError('Unexpected RTSP patch length')
    media[914652:914652+1040] = p
    for i, pos in enumerate((918644,918648,918924)):
        media[pos:pos+4] = m[i*4:i*4+4]
    if sha(media) != PATCHED: raise ValueError('RTSP app hash mismatch')
    print('PASS: original exact hash, RAM helper and SD-backed media candidate hashes; no application written.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('app',type=Path,help='Your own extracted anyka_ipc, kept private')
    p.add_argument('--hardware-template',type=Path)
    a=p.parse_args()
    try: verify(a.app,a.hardware_template)
    except (OSError,ValueError) as e: p.error(str(e))
