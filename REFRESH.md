# X9 December platform refresh

The rechunked stable image reached login in an isolated UEFI guest. Physical X9 testing remains outstanding.
Test stable first, then x9-next. Keep a known-good deployment for rollback.
The camera tag retains the original manual workflow. Only stable moves latest and 45.

The candidate replaces the loose IPU7 binary with Fedora intel-vsc-firmware
20261124-1.fc45. Both build and image checks require its decompressed SHA-256.
Validate IMX471 video after cold boot and resume before promoting this change.
Compare x9 camera test with x9 camera test software under identical lighting.
Check all speakers, headphones, dock routing and external screens.
Compare x9 doctor before and after a cold boot without the YubiKey, then
reconnect it. Keep password fallback available. No key enrollment changes are needed.

## Private firmware

On the 21VV X9-15p, run these from the checkout as your normal user if you
have permission to use the Lenovo package on this device. The first command
uses the cached payload if available. Otherwise it needs curl and innoextract
to fetch and extract the [Lenovo package](https://download.lenovo.com/pccbbs/mobiles/n4qhi16w_v2_2_.xml).
Both the installer and the Lenovo/FwImage 5.8.1.7779 payload have pinned
SHA-256 checksums. The second command uses sudo for the local copy.

```bash
scripts/personal --check
scripts/personal --install
```

Stay on the signed latest channel. Fully reboot into a build containing this
change. A soft reboot keeps the running kernel and its loaded drivers.
Check the order and the filename with

```bash
journalctl -b -o short-monotonic -g 'Switching root|intel_ish_ipc|ISH loader|ishtp'
ls /sys/bus/ishtp/devices/
```

Expect the ISH request after switch-root, the SKU-specific filename
`ish_ptl_53c4ffad_126d57fb.bin` and no loader errors. Check again after
suspend and resume. If the generic file still loads, check the symlink,
the cached hash and SELinux denials. Hardware validation is pending.

The image omits only intel_ish_ipc from dracut so real-root udev probes it
when /etc is available. A normal system extension would arrive after the
original initrd probe. A symlink in the image points at the persistent
host file. Without that file the driver can still try its generic fallback.
When the distribution supplies this SKU, the build skips both changes.

To undo the local installation, delete only
`/etc/zirconium-x9/ish_ptl_53c4ffad_126d57fb.bin` and fully reboot.

## Native 7.4 camera and V4L2 relay

The stable profile now uses the pinned Fedora 46 7.4.0-59 kernel on Fedora 45
userspace. It includes signed VD55G1 privacy-LED and v4l2loopback modules. The
modules are signed with the `Zirconium X9 local camera modules` certificate;
enroll that certificate before booting the image. The private key stays in
GitHub Actions secrets or the local IR MOK directory.

The `v4l2-relayd` service publishes libcamera as `/dev/video50` with the label
`Hardware ISP Camera`. Raw ISYS nodes are disabled in WirePlumber. The relay
uses the `simple` libcamera pipeline so USB cameras are not captured.

Validate a PR candidate with [VALIDATION.md](VALIDATION.md) before merging.
Keep the previous deployment pinned until the candidate passes. The `x9-next`
IR lab remains on its separate pinned 7.3.11 kernel and does not include the
relay.
