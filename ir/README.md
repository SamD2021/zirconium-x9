# X9 infrared camera lab

Phase 3 ends at kernel binding and the media graph. Keep camera apps closed.
Do not start a stream, enable an illuminator, enroll a face or change PAM.
The public `x9-next` image contains the diagnostic and a pinned Fedora kernel.
The backport is a **private, temporary** derivative built on this laptop.
Ordinary PR jobs produce only the stable candidate. Dispatch **Build image**
on main with `variant=x9-next` after merge to publish a signed lab base.
Never promote the lab image to latest.

## Evidence on 21VV002AUS, BIOS 1.14

On December 28, 2026, Fedora 45 release and updates-testing returned
7.2.11-300.fc45 and updates returned 7.3.11-300.fc45. Both signed sensor
modules lacked TBE20A1. The older kernel lacks the bridge entry as well.
The Fedora 7.3.11 Red Hat patch adds the stock 402 MHz mapping. Its
VD55G1 and INT3472 sources still lack the matching ACPI and vana changes.
The sensor rejects an absent endpoint and uses generic subdevice registration.

Stable digest before testing (also the rollback image at the time) was
`sha256:e050ed38a75b5a162b0a43f73d0333d0312c1349ccb5dcb3ae8e20716481ef39`.
The two deployments have different boot arguments. Preserve both when
possible and check the current deployment indexes before pinning.

* Secure Boot enabled, lockdown integrity, Intel IPU7 staging driver.
* IMX471 bound and linked. TBE20A1 enumerated, unbound, missing from the graph.
  Both privacy LEDs registered and off. IPU suspended before and after inspection.
* A pre-existing IPU7 runtime PM error occurred on resume. Compare boot and
  resume logs separately. Physical IR identity and LED behavior remain unverified.

## Sources and refresh

The [upstream v2 thread](https://lore.kernel.org/linux-media/20260929092700.1776966-1-koreev.r@gmail.com/)
targets the X1 Carbon Gen 14. The patch headers preserve Ruslan Koreev's
authors, message IDs, sign-offs and Git blob IDs. Patches 1, 3 and 4 are
mailing-list revisions, not assumed merged commits. Omit patch 2 because
Fedora ships it. Patch 5 locally switches to the sensor-specific V4L2
registration path which requests the privacy LED in v4l2-fwnode.c.
A registered LED alone cannot establish illumination during capture.
The upstream discussion reports intermittent I²C arbitration loss and
used the IPU6 path for IPU7. Do not assume its stream formats work here.

Before refreshing, query Fedora again and inspect the source plus Fedora
delta, module aliases, RGB support, link frequency, endpoint deferral,
privacy LED registration and sensor model check. Use a complete signed
Fedora package set if it covers all fixes. In that case skip local compilation,
signing and MOK enrollment and test the signed x9-next image directly.
Otherwise update kernel-release, RPMS and SHA256SUMS together after review.
A missing pinned RPM or changed checksum must stop the build.

## Local build

On Fedora x86_64 use dnf5, rpmkeys, rpm2cpio, cpio, tar, xz, patch, GCC,
make, binutils, OpenSSL, kmod, jq, Podman, Skopeo and just. Use a recursive
checkout. From its root run as the regular user

```bash
dnf --repo=fedora --repo=updates --repo=updates-testing --refresh repoquery --arch=x86_64 kernel-core
lab=$PWD/.private/ir-lab
mkdir -p "$lab"
k=$(cat ir/kernel-release)
(cd "$lab" && dnf --repo=fedora --repo=updates download "kernel-devel-$k")
(cd "$lab" && dnf --repo=fedora --repo=updates --repo=updates-source --repo=fedora-source download --source "kernel-$k")
scripts/ir-compile "$lab" "$lab/build"
scripts/ir-sign "$lab/build"
scripts/ir-image "$lab/build" signed
```

Use a fresh output directory per compilation. The signing command reuses
the dedicated module-only MOK under `~/.local/share/zirconium-x9/ir-mok`
(or XDG_DATA_HOME). Protect its unencrypted private key like a root credential.
Only the two signed modules, depmod config and Containerfile enter the
private build context. Keep the OCI export private and retain it for as
long as bootc refers to it. The local OCI transport does not enforce the
registry signature. Verify the exported digest before staging.

For a pre-merge rehearsal, build with BUILD_VARIANT=x9-next and
IMAGE_FULL=localhost/x9-ir:base exported, run just build, load, rechunk,
inspect and lint in order, then pass `rehearsal` instead of `signed`.
This tests packaging without exporting a deployable image.

## One-time enrollment and testing

Only after passing checks, confirm the SHA-256 fingerprint printed by
ir-sign, keep a LUKS recovery method available and inspect bootc status.
Enroll the public certificate interactively on the laptop. Set a temporary
password at the prompt and confirm **Enroll MOK** with that password in
MokManager on the next full reboot. Stay on stable for enrollment.

```bash
cert="${XDG_DATA_HOME:-$HOME/.local/share}/zirconium-x9/ir-mok/cert.der"
openssl x509 -inform DER -in "$cert" -noout -fingerprint -sha256
sudo mokutil --import "$cert"
# After reboot
sudo mokutil --test-key "$cert"
sudo bootc status
sudo ostree admin status
```

Pin the booted stable deployment using `sudo ostree admin pin INDEX` with
the index determined above. With no staged updates and the certificate
confirmed enrolled, set OCI to the private absolute path printed by ir-image.
Use `skopeo inspect --format '{{.Digest}}' "oci:$OCI"` to compare the digest.
Stage with `sudo bootc switch --transport oci "$OCI"` and inspect bootc
status again. Use a full reboot, never a soft reboot.

Run `sudo x9 camera ir-status --json` after boot and after each of three
manual suspend/resume cycles. On stable run `sudo scripts/x9 camera ir-status --json`
from the checkout. Require Secure Boot, integrity lockdown, both expected
drivers bound and linked, both privacy LEDs registered, no unresolved
probe/CSI/regulator errors, working ISH and Panel Replay, and suspended
IPU and sensor runtime status once idle. Check the selected module paths,
signers and the kernel log for signature and sensor ID failures. Compare
three 10-minute idle averages on battery against stable at identical
brightness, refresh rate, profile, foreground content and settled load.
A repeatable increase above 0.3 W fails the test.

On failure choose the pinned deployment at boot, or use
`sudo bootc rollback` and reboot. Restore normal tracking with
`sudo bootc switch --enforce-container-sigpolicy ghcr.io/samd2021/zirconium-x9:latest`
and check bootc status. After retirement, verify stock modules, then use
`sudo mokutil --delete "$cert"` and confirm removal in MokManager if no
other deployments need the key. Review LED wiring before Phase 4.
