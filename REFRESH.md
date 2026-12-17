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
It requires Podman, Skopeo, curl, innoextract, flock and the repository public key.
It checks the signed remote digest, then builds localhost/x9-personal locally.
Only use this with permission to use the Lenovo driver on your device.
[Lenovo metadata](https://download.lenovo.com/pccbbs/mobiles/n4qhi16w_v2_2_.xml)
identifies the installer. The Lenovo/FwImage version 5.8.1.7779 differs from
the Intel copy. The script checks both installer and payload SHA-256.
The extracted binary stays in the user cache. Never push the local derivative.
The derivative is unsigned. Local bootc transport, initramfs inclusion and
the machine-specific ISH lookup still require validation before deployment.
