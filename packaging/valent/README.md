# Valent on Fedora 45

The [libdex release notes](https://github.com/GNOME/libdex/blob/main/NEWS)
for GNOME 51 require callers to initialize the library. With Terra's
df82168 build, an incoming LAN connection could abort in
`on_incoming_connection` → `dex_future_new_reject`. The patch calls
`dex_init()` before plugin initialization and links the executable to libdex.

Both image recipes run `scripts/build-valent` after staging. For just the RPMs,
run `just prepare && scripts/build-valent`. The script verifies Terra's Fedora
45 source RPM against a pinned SHA-256 and builds it in rootless Podman.
The resulting unsigned local packages go into the staged mkosi.packages
repository. The original Terra package request selects the local build.
The image checks require the RPM-owned marker and activation files.

## Home Wi-Fi

From the laptop, with the home Wi-Fi profile active and its zone unset, run

```sh
scripts/valent-network apply "$WIFI_UUID" "$IPV4_SUBNET"
```

Use the profile UUID from `nmcli connection show --active` and the private
IPv4 CIDR from `ip -4 route`. One sudo invocation covers the transaction.
The dedicated x9-home zone permits KDE Connect from that subnet, retains
dhcpv6-client, and disables forwarding. Creating or removing the zone reloads
firewalld and may discard unrelated runtime-only rules. To restore the
profile's default zone, use the same arguments with `rollback` instead of
`apply`. The image does not store the profile UUID or subnet.

## Retirement

After deployment check `rpm -qf /usr/share/valent/x9-dex-init`, confirm
Valent's process maps contain no valent-dex-init.so and test both directions
of file transfer with KDE Connect open. Restart Valent and reconnect Wi-Fi,
then repeat after suspend. Verify other Wi-Fi profiles retain their zones.
Remove the temporary nixdots launcher after these checks pass.
When Terra ships a fixed package, repeat the incoming connection test on
that package before removing the RPM build steps, marker and assertions.
