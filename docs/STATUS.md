# Delivery status

Approved scope: complete daily-use native desktop, not merely a nested demo.
The user approved KWin/Plasma as the main window-management route on
2026-09-28. The existing Smithay results below remain experimental evidence.
The isolated KWin candidate booted on 2026-09-28 and passed initial login,
GTK/Qt window, tiling, and shell-restart checks. A second verified build now
includes the Forge dark theme, centered Dock, and pinned installed applications;
the final-image VM displayed it and opened/tiled Thunar and XFCE Terminal.
Daily-service, stability, and performance gates remain pending. See
`plans/2026-09-28-kwin-plasma-desktop-design.md` and
`evidence/kwin-candidate/visual-acceptance.md`.
An initial no-app 60-second measurement exceeded the 400 MiB PSS target;
Qt Quick software rendering improved the disposable overlay measurement but
also remained over target. The fourth pinned image started a fresh software
Qt Quick session: exact KWin plus Plasma Shell counters averaged 332.40 MiB
PSS and 0.067% of one CPU core for 60 seconds, meeting those two VM targets.
The fifth pinned image added the signed Plasma volume applet and Qt audio
dependency. Its live slider changed PipeWire's output volume. The fresh-login
Forge-layout 60-second result met the targets at 323.10 MiB PSS and 0.083% CPU;
a hot layout reset in the same VM had earlier measured 461.26 MiB PSS and
remains a separate memory-recovery concern.
See `evidence/kwin-candidate/software-backend-acceptance.md` and
`evidence/kwin-candidate/audio-v5.md`. Frame/launcher latency, remaining M3
services, long-term stability and default-switch gates remain open.
The v4 viewer was recovered after two concurrent 4 GiB test guests exhausted
the 7.7 GiB builder. The Forge theme now requests a 0.5 KDE animation-duration
factor; a live window launch, drag and close check passed, while measured
frame and noVNC latency remain pending. See
`evidence/kwin-candidate/window-response-v4.md`.

The v7 candidate adds Chinese-default localization with English fallback.
Both language selections were verified across normal restarts, including real
Fusion tooltips and terminal locale output. Chinese Thunar and Firefox UI were
also checked. The earlier v6 locked-session exit encountered a kernel wait and
was preserved with VM state, disk snapshot and NVRAM; this remains a separate
stability issue. See `evidence/kwin-candidate/i18n-v7.md`.

The v8 candidate includes the Fcitx runtime and KWin virtual keyboard default.
Its fresh isolated Wayland login displayed the Fcitx Pinyin welcome prompt and
shut down cleanly. The 6094 guest separately passed Qt/GTK Chinese
composition, cross-toolkit clipboard text and Thunar-to-Mousepad file drag/drop.
See `evidence/kwin-candidate/ime-clipboard-dnd.md`.

| Milestone | Status | Required evidence |
|---|---|---|
| M0 baseline/build environment | In progress | >=30 GiB workspace, fixed R-OS/XFCE metrics |
| M1 Smithay compositor | Passed scoped experimental milestone | Nested/DRM GTK+Qt input, focus/move/resize/wheel, LightDM crash recovery; spec/quality review passed |
| M2 Smithay native shell | Passed scoped experimental milestone | Native Qt shell, real GIO launch, task/workspace policy, nested and DRM shell-crash survival; spec/quality review passed |
| KWin/Plasma candidate | Initial boot/window and Forge visual acceptance passed; full acceptance pending | Pinned isolated image, ordinary-user Wayland session, GTK/Qt windows, maximize/tile/Alt-Tab, shell-crash survival, centered Dock and real launchers; greeter return and further window paths pending |
| M3 Smithay daily integration | In progress (experimental) | IME, clipboard, notifications/tray, lock, outputs, portals/audio; notification and StatusNotifier tray slices verified in isolated VM |
| KWin M3 daily integration | In progress; volume, Qt/GTK Chinese input, guest GTK↔Qt text clipboard, Thunar→Mousepad file drag/drop and isolated v8 Fcitx first boot verified | Clean-profile Forge theme defaults, XWayland input, Windows↔guest clipboard, notifications/tray, authenticated lock, outputs, portals/screen sharing and Windows-side audio listening remain |
| M4 apps/stability | Pending | KWin app matrix, persistence, 8-hour soak, 20 session cycles |
| M5 delivery | Pending | KWin performance gates, artifacts/image, default switch/recovery |

Do not switch the user's default session while any required gate is pending.

The 2026-12-02 audit records local fixes, earlier runtime evidence, and the
remaining conditions for each module. [Project audit](evidence/2026-12-02-project-audit.md)

## P3 repeatable desktop smoke check

Reviewed 2026-12-01. The isolated v8 boot started Fcitx. Chinese input and
GTK↔Qt clipboard passed in the earlier 6094 guest. The earlier lock-screen check
used privileged test control to clear the lock. A single run covering all four
steps, including password rejection and unlock, is pending.
[v8 boot][p3-boot] · [6094 input and clipboard][p3-ime] · [Lock screen][p3-lock]

For the next run, obtain the existing v8 raw image and verify its SHA-256 using
the receipt. Use a software-rendered x86_64 QEMU guest (2 vCPU, 4 GiB, 1280×800)
with a fresh disposable qcow2 overlay, separate UEFI state and access to the
guest console and QMP. Use an ordinary test account with a password. Disable
automatic login and keep privileged test unlock controls disabled in the
overlay. [v8 image receipt][p3-image]

1. **Start.** Select `ForgeDesktop (KWin)` in LightDM and sign in. Confirm an
   ordinary-user Wayland session, KWin and `plasmashell`. Open GTK Mousepad and
   Qt System Settings side by side.
2. **Input.** In the Qt keyboard test field, type `nihao` with Fcitx Pinyin and
   commit `你好`. In Mousepad, type `shijie` and commit `世界`. Verify the
   candidate appears at the text cursor in each app.
3. **Clipboard.** Use the guest apps' menus to copy `世界` from Mousepad and
   paste it after `你好` in Qt. Copy `你好世界` from Qt and paste over the
   `世界` text in Mousepad. Confirm both directions produce `你好世界`.
4. **Lock and unlock.** Lock from Plasma. Submit one incorrect password and
   confirm the desktop remains inaccessible. Unlock with the test account's
   correct password and verify that both windows still display `你好世界`.

Record the image SHA-256, VM configuration and each step's result with guest
screenshots and an independent QMP frame of the lock screen. Preserve the
relevant guest session log if locking or unlocking fails. Keep passwords out of
the evidence.

[p3-boot]: evidence/kwin-candidate/ime-clipboard-dnd.md#isolated-v8-image-and-first-boot
[p3-ime]: evidence/kwin-candidate/ime-clipboard-dnd.md#observed-behavior
[p3-lock]: evidence/kwin-candidate/visual-acceptance.md#shutdown-and-performance-observations
[p3-image]: evidence/kwin-candidate/kwin-ime-v8-image-receipt.json
