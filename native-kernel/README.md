# Native 7.4 camera kernel

This directory builds the stable image's native camera kernel layer. It uses
Fedora 46's signed 7.4.0-59 kernel RPMs on the Fedora 45 userspace, then builds
and signs the two out-of-tree camera modules against that exact kernel.

## Pinned inputs

- `kernel-release` is the expected `kernel-core` release.
- `RPMS` lists SHA-256, filename, and URL for every RPM. The URLs point at
  Koji's Fedora-signed tree, not the unsigned Koji artifact tree. The F46
  binutils RPM is builder-only; it supplies the `libopcodes` needed by the
  kernel's `objtool`.
- `f46.asc` is the Fedora 46 package-signing key.
- `../relay/v4l2loopback.source` pins the loopback source tag, URL, and
  SHA-256.
- `../ir/patches/05-privacy.patch` is the VD55G1 privacy-LED registration fix.

The CI certificate secret may be PEM or DER. `scripts/build-native-kernel`
normalizes it to DER before passing it to the build, so the image always
contains `cert.der`.

## Build

```bash
just fetch-native-kernel
X9_CAMERA_MODULE_SIGNING_KEY=/path/to/key.pem \
X9_CAMERA_MODULE_SIGNING_CERT=/path/to/cert.der \
just build-native-kernel
```

The build is multi-stage. The builder installs the pinned RPMs, applies the
Fedora delta and the local VD55G1 patch, builds both modules, and signs them.
The final stage installs only the runtime kernel RPMs and signed modules, then
rebuilds the initramfs and runs `bootc container lint`.

## Updating the pin

1. Download the new signed RPMs and source RPM.
2. Verify them with `rpmkeys --checksig` against `f46.asc`.
3. Update `kernel-release` and every checksum/URL in `RPMS`.
4. Re-run the build and the full `VALIDATION.md` matrix.
5. Review any Fedora delta changes to `vd55g1` before accepting the new pin.
