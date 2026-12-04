# ForgeDesktop compositor

This is the experimental Smithay compositor for the Qt shell. ForgeDesktop's
main desktop route uses KWin and Plasma. [Desktop design](../../docs/plans/2026-09-28-kwin-plasma-desktop-design.md)

`forge-compositor --nested` opens an X11 output window and serves native Wayland
clients on `forge-wayland-0` inside the current user's `XDG_RUNTIME_DIR`.
`--nested-multi` exposes two outputs through the same nested host window.
Run as an ordinary user with a private `XDG_RUNTIME_DIR`. Closing the host
window exits the compositor.

Rendering uses Smithay Pixman and its output damage tracker. No GL renderer is
compiled in. The nested transport uploads damaged rectangles only; it splits scanline uploads to the X server's maximum request size. This
transport must be benchmarked before any frame-time or CPU claim.
`--drm /dev/dri/cardN` uses libseat session access, libinput, DRM dumb buffers
and vblank-driven page flips on an active login seat. The marked DRM candidate
exercised two outputs, layout/scale preview and recovery after unplug. Absolute
pointer mapping and hardware mode selection still have acceptance gaps.
[DRM display evidence](../../docs/evidence/m3/display/README.md) ·
[Interoperability limits](../../docs/evidence/m3/interoperability-checkpoint.md)

The adapter serves native Wayland windows with focus, movement, resizing,
maximize/fullscreen, selection and text input. It supervises XWayland, Fcitx,
the Qt shell and the notification daemon. The shell receives a private inherited
socket pair for typed desktop controls. Authenticated locking and portal capture
remain experimental M3 work. [Shell protocol](../../docs/design/shell-protocol.md) ·
[Input and XWayland evidence](../../docs/evidence/m3/interoperability-checkpoint.md)

## Dependency provenance

- `smithay = 0.7.0`, MIT, https://github.com/Smithay/smithay
- crates.io source SHA-256:
  `740cea6927892bc182d5bf70c8f79806c8bc9f68f2fb96e55a30be171b63af98`
- `Cargo.lock` fixes the dependency graph and each registry source checksum.
- Protocol handler structure follows Smithay's MIT-licensed `examples/minimal.rs`;
  software rendering and window management are ForgeDesktop code.
- X11 transport uses Smithay's re-export of x11rb (MIT/Apache-2.0), avoiding an
  application FFI boundary. Pixman/libinput/DRM/libseat system packages belong to
  the ForgeOS package lock. Record their installed versions in build evidence.

## Development checks

Run `cargo test --workspace --locked`, `cargo fmt --check`, and Linux
`cargo clippy --workspace --all-targets --locked -- -D warnings`.
Windows policy tests do not compile or validate the Linux compositor adapter.

The isolated runtime harness is `tests/nested_smoke.sh`, with real GTK/Qt test
clients and a scoped Xvfb input driver. Scoped M1 evidence also covers ordinary
DRM input and LightDM greeter recovery after compositor failure.
[Nested evidence](../../docs/evidence/m1/nested-validation.md) ·
[DRM and LightDM evidence](../../docs/evidence/m1/drm-validation.md)
