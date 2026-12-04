# ForgeDesktop KWin/Plasma candidate files

`session/forge-kwin-session` is a fixed ordinary-user wrapper for the upstream
Plasma Wayland launcher. `session/forgedesktop-kwin.desktop` makes the candidate
selectable at login and advertises KDE first so its session services and portal
backend are selected. The wrapper launches the Arch `plasma-workspace` helper;
the exact path must be checked against the pinned 2026/08/01 package before
image construction. In this software-rendered VM candidate the wrapper selects
Qt Quick's software scene graph backend for the ForgeDesktop session. This
environment is session-local; selecting XFCE does not inherit it. The software
backend omits some Qt Quick shader effects and requires application checks.

Run the repository-asset producer from a clean exact-commit checkout. Give it
a new output path whose parent already exists.

```sh
python3 tools/build_plasma_bundle.py --repository-assets \
  --output /absolute/new-arch-bundle --version 0.2.1
python3 tools/build_plasma_bundle.py --repository-assets --profile ubuntu-26.04 \
  --output /absolute/new-ubuntu-bundle --version 0.2.1
```

For externally prepared `--staging` inputs, follow the profile's
`repository_asset_sources()` mapping and its dependency inventory. It includes
the Chinese window-control catalogue, the CompatForge sync script and units,
and the provider adapter and lock. Give mode 0755 to the session wrapper, the
CompatForge sync script and the Ubuntu helper where present. The other payloads
have mode 0644. [Asset mapping](../tools/build_plasma_bundle.py#L501) ·
[Arch inventory](dependencies.json) · [Ubuntu inventory](dependencies-ubuntu.json)

The producer records the source commit and exact bytes in `bundle.json`. ForgeOS
pins the receipt digest independently and verifies the full runtime closure and
its licenses. [Ubuntu profile](../docs/plans/2026-10-05-ubuntu-desktop-integration.md)

The global theme uses public Plasma 6 theme and layout paths. It is installed
as an option: selecting it in the isolated user session applies the Forge
wallpaper, dark Breeze palette, top status panel and compact bottom task panel.
The bundle never changes the default login session or an existing user's
Plasma configuration. The Smithay and XFCE login entries remain available.

The Forge Dark Aurorae decoration handles ordinary server-decorated windows.
The top-panel widget requests actions for the current maximized task through
Plasma's task model. KWin still owns focus, movement, tiling and permissions.
The widget excludes the verified `firefox.desktop` client-drawn header so its
own controls remain the only set. Other client-drawn AppIds require an explicit
compatibility check before adding them to that exclusion. The optional Forge
theme sets borderless maximized windows for Fusion Mode; do not apply
that setting to another session or an existing user's profile automatically.
