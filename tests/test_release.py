import hashlib
import importlib.util
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SD=ROOT/'sd/control'
spec=importlib.util.spec_from_file_location('prepare_sd',ROOT/'tools/prepare_sd.py')
prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)

def run_awk(file, data):
    return subprocess.run(['awk','-f',str(SD/file)],input=data,capture_output=True)

def parsed(data):
    r=run_awk('config.awk',data);return r,dict(x.split(b'=',1) for x in r.stdout.splitlines() if b'=' in x)

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.cfg=(SD/'camera.conf.example').read_bytes().replace(b'YOUR_WIFI',b'SyntheticAP').replace(b'YOUR_PASSWORD',b'SyntheticPassword123')

    def test_patch_hash_guards(self):
        script=(SD/'hostapd').read_text()
        found=re.findall(r'\$\(sha "\$SD/([^"\n]+)"\)" = ([0-9a-f]{64})',script)
        self.assertGreaterEqual(len(found),10)
        for name,expected in found:
            self.assertEqual(hashlib.sha256((SD/name).read_bytes()).hexdigest(),expected,name)
        self.assertNotIn('sha "$SD/_ht_ap_mode.conf"',script)
        subprocess.run(['sh','-n',str(SD/'hostapd')],check=True)

    def test_template_valid(self):
        r,v=parsed(self.cfg);self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(v[b'control_bytes'],b'1 1 1 0 0 0 255 255 255 0 255 255')
        self.assertEqual(v[b'time.posix_tz'],b'UTC0')
        self.assertEqual(v[b'main.resolution'],b'2304x1296')
        self.assertEqual(v[b'sub.resolution'],b'640x360')
        self.assertEqual(parsed(self.cfg.replace(b'\n',b'\r\n'))[1],v)
        self.assertEqual(parsed(self.cfg.replace(b'rtsp_enabled=1',b'rtsp_enabled=0'))[1][b'control_bytes'],b'1 0 1 0 0 0 255 255 255 0 255 255')

    def test_invalid_config(self):
        cases=[(self.cfg.replace(b'ntp_server=off',b'ntp_server=8.8.8.8'),b'ntp_not_private_host'),
               (self.cfg.replace(b'fps=15',b'fps=20'),b'fps'),
               (self.cfg.replace(b'night_mode=ir',b'night_mode=auto'),b'night_mode_only_ir_supported'),
               (self.cfg.replace(b'[onvif]\n',b'[onvif]\nenabled=1\n'),b'duplicate_key'),
               (self.cfg.replace(b'SyntheticPassword123',b'$(echo hi)'),b'wifi_password')]
        for content,error in cases:
            r,v=parsed(content);self.assertNotEqual(r.returncode,0);self.assertEqual(v.get(b'CONFIG_ERROR'),error);self.assertNotIn(b'password',v)
        r,_=parsed((SD/'camera.conf.example').read_bytes());self.assertNotEqual(r.returncode,0)

    def test_ntp_and_tuning(self):
        c=self.cfg.replace(b'ntp_server=off',b'ntp_server=192.168.1.1').replace(b'timezone=UTC',b'timezone=Europe/Madrid').replace(b'brightness=stock',b'brightness=65')
        r,v=parsed(c);self.assertEqual(r.returncode,0);self.assertEqual(v[b'time.posix_tz'],b'CET-1CEST,M3.5.0/2,M10.5.0/3');self.assertEqual(v[b'control_bytes'],b'1 1 1 0 0 0 65 255 255 0 255 255')

    def test_marker_generation_and_validation(self):
        a,b=prep.generate_marker(),prep.generate_marker();self.assertNotEqual(a,b);self.assertEqual(prep.validate_marker(a),a)
        self.assertEqual(run_awk('ap-marker.awk',a).returncode,0)
        for bad in [a+b'interface=wlan0\n',a.replace(b'channel=1',b'channel=6'),a+b'unknown=yes\n',a.replace(b'\n',b'\r\n')]:
            with self.assertRaises(ValueError):prep.validate_marker(bad)
            self.assertNotEqual(run_awk('ap-marker.awk',bad).returncode,0)

    def test_stage_private_only(self):
        with tempfile.TemporaryDirectory(dir=ROOT.parent) as tmp:
            p=Path(tmp)/'private'; stage=prep.prepare(p)
            self.assertEqual((stage/'_ht_ap_mode.conf').read_bytes(),(p/'ap-marker.private.conf').read_bytes())
            self.assertTrue((stage/'camera.conf').is_file());self.assertFalse((stage/'camera.conf.example').exists());self.assertEqual((stage/'camera.conf').read_bytes(),(SD/'camera.conf.example').read_bytes())
            with self.assertRaises(ValueError):prep.prepare(p)
            with self.assertRaises(ValueError):prep.prepare(ROOT/'private')

    def test_wifi_only_fallback(self):
        data=b'[wifi]\nmode=sd\nssid=SyntheticAP\npassword=SyntheticPassword123\n'
        self.assertEqual(run_awk('wifi-config.awk',data).returncode,0)
        self.assertNotEqual(run_awk('wifi-config.awk',data+b'[time]\nntp_server=off\n').returncode,0)
        v=parsed(data)[1];self.assertEqual(v[b'control_bytes'],b'1 0 1 0 0 0 255 255 255 0 255 255')

    def test_private_files_absent(self):
        self.assertEqual({p.name for p in SD.iterdir()},set(prep.FILES))
        self.assertFalse((SD/'camera.conf').exists());self.assertFalse((SD/'_ht_ap_mode.conf').exists())
        for p in ROOT.rglob('*'):
            if p.is_file():
                self.assertNotIn(p.suffix.lower(),{'.bin','.img','.dump','.rom','.log','.7z'})

if __name__=='__main__':unittest.main()
