# Camera validation

Use this checklist for the stable native 7.4 + V4L2 relay candidate. Record the
candidate tag, digest, date, and results before merging.

## Candidate

- PR:
- Image tag:
- Digest:
- Kernel:
- Tester:
- Date:

## Prerequisites

- [ ] `X9_CAMERA_MODULE_SIGNING_KEY` and `X9_CAMERA_MODULE_SIGNING_CERT` exist
      in GitHub Actions secrets.
- [ ] The `Zirconium X9 local camera modules` certificate is enrolled in MOK.
- [ ] Current deployment is recorded and pinned for rollback.
- [ ] Camera applications are closed during command-line tests.

## Boot and security

- [ ] `uname -r` is `7.4.0-59.fc46.x86_64`.
- [ ] `bootc status` reports the candidate digest.
- [ ] Secure Boot is enabled and lockdown is `integrity`.
- [ ] `modinfo -F signer vd55g1 v4l2loopback` reports
      `Zirconium X9 local camera modules`.
- [ ] `mokutil --test-key /usr/share/zirconium-x9/module-signing/cert.der`
      succeeds.
- [ ] `x9 camera ir-status --json` shows both sensors bound and linked.

## RGB camera

- [ ] `cam -l` lists IMX471 and VD55G1.
- [ ] IMX471 streams 1080p30 through libcamera/PipeWire.
- [ ] The timing helper applies the expected low-light profile.
- [ ] Snapshot and Cosmic Camera show a correct image.
- [ ] The llvmpipe workaround remains active and no colored bands appear.

## V4L2 relay

- [ ] `/dev/video50` exists and is named `Hardware ISP Camera`.
- [ ] `v4l2-ctl --list-devices` shows one relay camera.
- [ ] Raw ISYS nodes are absent from `wpctl status`.
- [ ] `v4l2-ctl -d /dev/video50 --stream-mmap --stream-count=300` completes
      without errors.
- [ ] Chromium, Firefox, Slack/Electron, Snapshot, and Cosmic Camera each see
      one working camera.
- [ ] A USB webcam, if attached, is not captured by the relay.

## IR behavior

- [ ] VD55G1 binds and links at 402 MHz.
- [ ] The private preview helper captures 804x704 Y10 at about 47.85 FPS.
- [ ] The IR privacy LED turns on during streaming and off afterward.
- [ ] No frames are saved.
- [ ] The IR illuminator remains off.

## Power and lifecycle

- [ ] IPU and both sensors return to runtime suspend when idle.
- [ ] Three consecutive relay starts succeed.
- [ ] Suspend/resume preserves the camera and relay.
- [ ] No new ISYS reopen failures beyond the known streamoff warning.

## Results

| Area | Result | Notes |
| --- | --- | --- |
| Boot/security | | |
| RGB camera | | |
| V4L2 relay | | |
| IR behavior | | |
| Power/lifecycle | | |

## Rollback

Keep the current deployment pinned. If the candidate fails, select the pinned
deployment at boot or run:

```bash
sudo bootc rollback
sudo systemctl reboot
```
