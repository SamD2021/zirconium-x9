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

The local script scripts/personal accepts latest or x9-next (default).
It requires Podman, Skopeo, curl, innoextract, flock, jq, just, the repository public key and a recursive checkout.
It checks the signed remote digest, then builds localhost/x9-personal locally.
Only use this with permission to use the Lenovo driver on your device.
[Lenovo metadata](https://download.lenovo.com/pccbbs/mobiles/n4qhi16w_v2_2_.xml)
identifies the installer. The Lenovo/FwImage version 5.8.1.7779 differs from
the Intel copy. The script checks both installer and payload SHA-256.
The extracted binary stays in the user cache. Never push the local derivative.
The builder regenerates the initramfs, checks the embedded binary, rechunks,
and runs image assertions and bootc lint before replacing the local tag.
The personal derivative is unsigned. The VM tested local OCI transport with
the candidate. Actual ISH detection on the laptop remains unverified.

## Boot and recovery

Start with `sudo bootc status` and keep your LUKS recovery method available.
Choose one target. These commands stage a deployment for the next reboot.
Check `sudo bootc status` again before rebooting manually.

- To follow stable, run `sudo bootc switch --enforce-container-sigpolicy ghcr.io/samd2021/zirconium-x9:latest`. If already tracking latest, use `sudo bootc upgrade`.
- To test Fedora camera firmware, run `sudo bootc switch --enforce-container-sigpolicy ghcr.io/samd2021/zirconium-x9:x9-next`.
- For a specific signed build, replace the colon and tag with @sha256 and the digest below, retaining the colon after sha256. A digest stays pinned until you switch again.
- For recovery, choose the previous deployment in the boot menu, or run `sudo bootc rollback` and reboot. Check the selected channel afterwards.

| December 17 signed release | Manifest digest |
|---|---|
| latest and 45 | sha256:5d5e77110620988147ea122b4791c977a71580270e721e9611a2b7a14a982127 |
| x9-next | sha256:226c149b3e01a78ea41caa4be5d25a2aea7b638867fb2c49129ffd7578ac9005 |

## Personal deployment

Only use a private local image you built and trust. Local OCI transport does
not enforce the registry signature. Keep the directory private and preserve
it while bootc refers to it. From the repository root, rebuild and export
a new version for each update. Inspect the digest before staging.

```bash
set -eu
scripts/personal x9-next
umask 077
id=$(podman image inspect localhost/x9-personal:latest --format '{{.Id}}')
dir="$HOME/.local/share/zirconium-x9/oci-${id:0:12}"
test ! -e "$dir"
mkdir -p "$dir"
skopeo copy containers-storage:localhost/x9-personal:latest "oci:$dir"
skopeo inspect --format '{{.Digest}}' "oci:$dir"
```

To stage the reviewed export, run `sudo bootc switch --transport oci "$dir"`
in the same shell. Return to the signed stable channel after testing.
Check `journalctl -b -k | grep -i 'ISH loader'` and the names under
`/sys/bus/iio/devices`. Leave desktop automation off until readings change
reliably. The optional desktop controls are documented in the nixdots X9 module.
