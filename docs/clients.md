# Local RTSP clients

Use the DHCP address reported by your router and use direct RTSP, not an official cloud account. Both endpoints are unauthenticated; keep them on a trusted isolated LAN, no WAN forwarding.

- Main: `rtsp://CAMERA_IP:554/main_ch`
- Sub: `rtsp://CAMERA_IP:8554/sub_ch`

## VLC

Open Media > Open Network Stream with either URL. Inspect Tools > Codec Information (Ctrl+J) to see video and audio tracks. Listen to the audio as well. Check the timestamp in the image. Stock stream settings and native AAC playback were verified on the owner camera.

## Frigate / NVR example

A typical two-input Frigate arrangement (adapt to your installed version and use actual address; example not hardware/client tested in this project):

```yaml
cameras:
  outdoor:
    ffmpeg:
      inputs:
        - path: rtsp://CAMERA_IP:554/main_ch
          roles: [record]
        - path: rtsp://CAMERA_IP:8554/sub_ch
          roles: [detect]
    detect:
      width: 640
      height: 360
      fps: 5
```

This is illustrative, not a complete version-specific Frigate configuration. Configure audio recording and other NVR features using your NVR's documentation. If using the substream for detection, make sure dimensions match actual decoded video. No ONVIF discovery, PTZ, talkback, or remote exposure API is implemented. Use direct RTSP.
