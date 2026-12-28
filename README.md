# Zirconium X9

An AMD64 bootc image for the Lenovo ThinkPad X9 15p Aura, built from
[Zirconium](https://github.com/zirconium-dev/zirconium) with a small mkosi
overlay.

The stable profile adds Fedora's Nix packages and persists `/nix` through a
bind mount backed by `/var/lib/nix`. A boot-time preparation service recreates
the store directories hidden by that mount and restores the Nix daemon
socket's baked-in SELinux context before socket activation. This avoids the
host-local `semanage` policy difference that previously prevented otherwise
compatible image updates from using bootc soft reboot. It also corrects the X9's combined
CS35L56/CS42L43 UCM speaker sequence so the CS42L43-driven tweeter pair is
enabled with the main speakers and disabled during headphone switching. The
ThinkPad Thunderbolt 4 Dock analog jack remains manually selectable but has a
lower automatic WirePlumber priority than the built-in speakers, so connecting
the dock does not steal audio output. The validated X9 camera payload is also
included in the stable image. The image uses Fedora's native 7.4 unified
`intel_ipu6` driver and a V4L2 relay so browsers and Electron applications see
one normal camera. Its Mesa llvmpipe workaround remains temporary until the
Intel GPU synchronization bug is fixed. The official ChatGPT launcher selects Chromium's native Wayland
Ozone backend, including Wayland input-method support, for both desktop and
terminal launches. A system-sleep hook also closes fprintd before hardware
suspend and starts it from a clean device session after resume, avoiding stale
fingerprint claims when DMS activates authentication while the lid is closing.

## Local Lenovo sensor hub firmware

The signed stable image supports a host-local Intel ISH file for the 21VV
X9-15p. No separate image, system extension or local initramfs rebuild is
needed. See [installation, rollback and display testing](REFRESH.md#private-firmware).

## Local commands

```bash
git submodule update --init --recursive
just cat-config
just build
just load
just build-native-kernel
just rechunk
just lint
```

`just build-native-kernel` requires `X9_CAMERA_MODULE_SIGNING_KEY` and
`X9_CAMERA_MODULE_SIGNING_CERT` in the environment. CI supplies them from
repository secrets. For a local build, point them at the existing IR MOK
material:

```bash
export X9_CAMERA_MODULE_SIGNING_KEY="$HOME/.local/share/zirconium-x9/ir-mok/key.pem"
export X9_CAMERA_MODULE_SIGNING_CERT="$HOME/.local/share/zirconium-x9/ir-mok/cert.der"
```

Stable builds use a pinned Fedora 46 kernel package set (7.4.0-59.fc46) on the
Fedora 45 userspace. The native `intel_ipu6` driver owns the IPU, with in-tree
IMX471 and VD55G1 drivers, IPU bridge, and INT3472 support. The old staging
`intel_ipu7` driver is not used.

Stable builds add pinned Intel IPU7 firmware, the libcamera stack,
experimental IMX471 SoftISP color tuning, and a verified roughly 33 fps
low-light timing profile. They also include two locally built and signed
out-of-tree modules:

- `vd55g1`, with the sensor-specific privacy-LED registration fix.
- `v4l2loopback`, which backs the V4L2 camera relay.

Both are signed with the `Zirconium X9 local camera modules` key. Secure Boot
requires that certificate to be enrolled through MOK. The private key is never
included in the image. `just build-camera` and the manually dispatched
`camera` variant contain the same native kernel and relay payload as `latest`.

After booting an X9 image, verify the host stack with:

```bash
cam -l
gst-launch-1.0 libcamerasrc gamma=2.4 contrast=1.25 saturation=1.45 \
  ! 'video/x-raw,width=1280,height=720,framerate=30/1' \
  ! videoconvert ! autovideosink
```

The `v4l2-relayd` service publishes the libcamera pipeline as
`/dev/video50`, labelled `Hardware ISP Camera`. Raw ISYS capture nodes are
hidden from WirePlumber, and the relay uses the `simple` libcamera pipeline so
a USB webcam is not captured by mistake. Verify the relay with:

```bash
v4l2-ctl --list-devices
v4l2-ctl -d /dev/video50 --stream-mmap --stream-count=300
wpctl status
```

Flatpak camera applications that bundle their own libcamera also bundle their
own tuning search path. The profile installs a narrow system override for
Cosmic Camera that exposes only a read-only copy of the IMX471 tuning file.
It also runs libcamera's GPU shader through Mesa llvmpipe as a temporary
workaround for the Intel GPU synchronization bug tracked in Red Hat bug
[2502786](https://bugzilla.redhat.com/show_bug.cgi?id=2502786). This removes
the colored horizontal bands without granting broad host filesystem access.

The manual `camera` workflow builds, rechunks, asserts, lints, signs, and
publishes `ghcr.io/samd2021/zirconium-x9:camera` without moving stable tags.
Same-repository PRs stage an unsigned image on GHCR after inspection and lint.
On merge, the workflow checks the source tree against the successful PR run
and signs that exact digest for `latest`, `45`, the commit tag, and the UTC date
tag. If the record is missing or mismatched, investigate before running a
manual stable build. Fork and Dependabot merges, direct pushes, scheduled
runs, and manual runs build fresh images.

The stable image is published as `ghcr.io/samd2021/zirconium-x9:latest` after
the complete build, rechunk, assertion, lint, and signing pipeline succeeds.

## Infrared camera

Stable includes the signed VD55G1 privacy-LED fix, so the IR indicator follows
streaming. The IR illuminator is not enabled and no LM3643 driver is included.
The private IR preview and cache-synchronization experiments remain outside
the image. See the [X9 infrared lab](ir/README.md) for the isolated `x9-next`
build, diagnostics, and rollback.

## Secure Boot and camera modules

The two out-of-tree camera modules are signed with the `Zirconium X9 local
camera modules` certificate. Enroll it once before booting an image that
contains them:

```bash
cert=/usr/share/zirconium-x9/module-signing/cert.der
openssl x509 -inform DER -in "$cert" -noout -fingerprint -sha256
sudo mokutil --import "$cert"
```

Confirm **Enroll MOK** in MokManager on the next reboot, then check:

```bash
mokutil --test-key /usr/share/zirconium-x9/module-signing/cert.der
modinfo -F signer vd55g1 v4l2loopback
```

The private key is supplied to CI through `X9_CAMERA_MODULE_SIGNING_KEY` and
is never included in the image.
