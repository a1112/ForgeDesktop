# ForgeDesktop 全量审计（2026-12-02）

基线为 `feature/ubuntu-app-support` 的 `c1e431c`。审计开始时，工作树已有 P3 复验记录以及 ForgeDark 阴影、打包校验和测试改动。本轮以 Mac 工作树、仓内历史证据、相邻仓库的本地 Git 引用和临时样本为依据。桌面运行结论沿用对应历史产物的证据。仅交付工作树改动，本机 Git 缺少 DCO 提交身份。[交付状态](../STATUS.md) · [项目约束](../../AGENTS.md)

## 子工程和入口

扫描可见和隐藏目录、项目清单、Git 子模块和工作树。仓内共有两个 Rust crate、两个 Qt/CMake 工程和一个 Electron 验证夹具。新增的 Ubuntu 布局属于 Plasma 配置。未发现独立嵌套仓库、额外工作树或未跟踪子工程。

| 模块 | 用户或维护入口 |
| --- | --- |
| KWin/Plasma Arch、Ubuntu | LightDM 选择 `ForgeDesktop (KWin)`。包装器选择固定的发行版 Plasma 启动路径。Ubuntu 提供应用缓存刷新入口和独立首登布局。[会话入口](../../plasma/session/forgedesktop-kwin.desktop) · [Ubuntu 集成](../plans/2026-10-05-ubuntu-desktop-integration.md) |
| CompatForge | 图形用户会话的 systemd timer 同步应用菜单，菜单通过固定客户端提交启动请求。[集成说明](../compatforge-desktop-integration.md) |
| 实验会话 | `forge-desktop-core` 提供策略模型，`forge-compositor` 处理 nested/DRM。Qt `shell` 和 `services/notifications` 有各自的 CMake 入口。Linux Electron 夹具、真实 GTK/Qt 探针和 noVNC 计时器随测试维护。[Rust workspace](../../Cargo.toml) · [Qt Shell](../../shell/CMakeLists.txt) · [通知服务](../../services/notifications/CMakeLists.txt) · [Electron 夹具](../../tests/fixtures/electron_probe/README.md) |
| 打包和测量 | Plasma 包按 Arch 或 Ubuntu 配置生成。实验会话使用独立的原生包。基准工具读取进程、帧、启动器和 noVNC 样本。[Plasma 打包](../../plasma/README.md) · [原生打包](../release-bundle.md) · [性能报告](../../tools/performance_report.py) |

## 本轮复现并修复

| 模块 | 复现与修复 | 本地复测 |
| --- | --- | --- |
| Plasma 打包入口 | `--repository-assets` 在含目录别名的临时根创建内部暂存目录，随后被自身的无链接校验拒绝。现在解析程序创建的临时目录，显式的输入和输出继续经过原校验。 | 同一 CLI 合成用例修复前抛出 `bundle path contains symlink`，修复后生成产物并读回收据。[CLI 回归](../../tools/tests/test_build_plasma_bundle.py#L225) |
| 打包和协议测试 | Mac 默认临时根的别名造成原 94 项测试出现 24 个错误和 1 个失败。改用物理路径后，额外发现本机文件系统把测试请求的 `04755` 保存为 `0755`，导致文件模式用例失真。测试夹具现在使用物理路径，检查稳定可复现的错误权限，并确认合同描述符测试确实读到被测文件。 | 默认环境全套通过。链接、硬链接、FIFO 和文件模式的拒绝测试通过。[模式回归](../../tools/tests/test_build_bundle.py#L98) · [合同文件回归](../../tools/tests/test_provider_files.py#L20) |
| CompatForge 同步入口 | `XDG_DATA_HOME` 或 `XDG_STATE_HOME` 为空时进入相对路径，导致同步失败。空值现在走普通用户的默认目录。 | 以临时用户目录及合成导出走 `main()`，检查启动器、状态和缓存刷新参数。[XDG 回归](../../tools/tests/test_compatforge_desktop.py#L72) |
| CompatForge 名称和编码 | 生产端以 LF 分隔字段，允许名字里的 Unicode 行和段分隔符。消费端用 Python `splitlines()` 误拆字段，中断整批同步，同时漏拒部分控制字符。改成按 LF 读字段，和生产端的控制字符规则对齐。 | 合成名称原样写入。DEL、C1 控制字符和无效固定命令继续被拒，未创建无效启动器。[名称回归](../../tools/tests/test_compatforge_desktop.py#L56) |
| 性能报告 | 旧报告拒绝完整的 `kwin_wayland` 与 `plasmashell` 采样，又可能在只实际采到一个进程时标为合格。现在识别两种会话的进程对，并要求每个原始样本包含完整进程对。 | 合成的缺项样本失去资格。重读仓内 6 份 KWin、1 份实验会话的历史采样，7 份均符合采样资格，原始数值与门槛一致沿用。[进程回归](../../tools/tests/test_performance_report.py#L62) · [历史 KWin 样本](kwin-candidate/kwin-v5-fresh-forge-idle.json) |
| Arch 软件包工具 | 同一 URL 重复输入时，已有缓存仍生成重复包记录。缺少缓存时还会重复提交同一文件名的分段。现按文件名合并重复 URL，并在暂存前拒绝对应同一文件名的不同 URL。 | 离线缓存用例仅生成一条记录，冲突用例不创建输出目录。[下载器回归](../../tools/tests/test_arch_fetch.py#L35) |
| 维护入口 | 旧 Plasma 人工暂存说明漏 6 个当前制品文件，按该清单暂存重现 `asset license records differ from bundled assets`。实验会话 README 和私有协议也落后于双输出、输入及继承通道实现。已更新产物入口、模式、协议命令和历史证据指向。 | 临时完整产物可读回 23 个 Arch 文件和 24 个 Ubuntu 文件。启动命令和脚本语法完成复查。[Plasma README](../../plasma/README.md) · [实验会话 README](../../crates/forge-compositor/README.md) · [私有协议](../design/shell-protocol.md) |

## KWin/Plasma 交互和日常集成

- **启动、会话退出。** 历史候选从 LightDM 以普通用户启动，GTK/Qt 窗口可用，Plasma Shell 崩溃后应用窗口保留。已有启动使用试验叠加层，仍待在选定镜像上手工选择会话、密码登录、注销以及验证 KWin 退出后返回 greeter。本地已留同一次登录的复验步骤。[首次启动](kwin-candidate/README.md) · [P3 复验](../STATUS.md#p3-repeatable-desktop-smoke-check)
- **锁屏认证。** 旧锁屏由特权测试控制解除，错误密码维持锁定和正确密码恢复原会话仍待实测。还需确认锁定时普通应用收不到输入、捕获遵守会话锁，并对 KWin/锁屏器异常恢复取证。本地可先依据 P3 记录准备普通测试账号和检查点。现场需要核对过哈希的 v8 镜像、一次性覆盖盘、控制台与 QMP。[旧锁屏记录](kwin-candidate/visual-acceptance.md#shutdown-and-performance-observations) · [v8 收据](kwin-candidate/kwin-ime-v8-image-receipt.json)
- **关闭和重启。** 历史 v6 的锁定会话忽略 ACPI，KWin/`kscreenlocker` 在退出时出现超过 247 秒的内核等待。记录给出了配套磁盘、UEFI 和 VM 状态。v7 的语言切换重启和 v8 正常关机各有通过记录。待在隔离环境试验锁定和解锁后的 ACPI、正常退出及回退，本地可先整理复验和留存项。[v6 锁定等待](kwin-candidate/i18n-v7.md#known-upstreamruntime-limits) · [v8 正常退出](kwin-candidate/ime-clipboard-dnd.md#isolated-v8-image-and-first-boot)
- **窗口和 Fusion 顶栏控件。** 首版紧凑表示未生成，Fusion 控件在改成直接渲染后已实测。Thunar、Terminal、System Settings 普通/最大化、恢复、最小化、关闭和 Firefox 客户端绘制的去重均有历史证据。后续仍需验证概览、虚拟桌面、完整焦点/指针路径、其他客户端装饰和操作全屏应用后的状态。本地可先补齐按应用和状态的测试矩阵。[窗口控制记录](kwin-candidate/r-os-window-controls.md) · [任务模型](../../plasma/plasmoids/org.forge.windowcontrols/contents/ui/main.qml#L38)
- **阴影和输出。** 已有工作树补丁打开 ForgeDark 阴影、四侧填充和焦点/非焦点 SVG 渐变，本轮通过资产回归及本地 SVG 转图。真实 KWin 仍需检查普通、最大化、全屏和缩放状态。Fusion 模型当前以活动任务为依据，双输出和虚拟桌面的控件归属、热插拔、100/150/200% 及模式回退待在两头来宾机确认，再决定控件应采取的跨输出行为。[阴影测试](../../tools/tests/test_build_plasma_bundle.py#L419) · [双输出约束](../plans/2026-10-05-ubuntu-desktop-integration.md#window-capability-assessment-and-remaining-gates)
- **语言和输入。** v7 实测中文和英文界面及重启持久性。两种语言环境都已预生成，KDE 设置仍提示当前发行版不支持自动生成语言环境。6094 来宾机上的 GTK/Qt 中文候选、双向文本剪贴板和 Thunar→Mousepad 拖放已有通过记录。v8 镜像首启观察到预设测试用户的 Fcitx 欢迎提示。待复验干净用户首次应用 Forge 主题、同一来宾机输入/剪贴板、应用快捷键路径、XWayland 候选及退出重登。本地已有文本和通过标准。[双语验证](kwin-candidate/i18n-v7.md) · [输入/剪贴板与拖放](kwin-candidate/ime-clipboard-dnd.md)
- **宿主剪贴板和 noVNC。** 6094 的 QEMU 缺少 vdagent 剪贴板通道，Windows↔来宾机双向粘贴仍待带通道的环境复验。历史 noVNC 第二窗口残片和按键丢失有记录，试验性重绘与浏览器配置修改已回退，页面重载曾恢复显示。复验条件是前台可见 viewer 与独立 QMP 帧，按连接数记录 RFB、画布和来宾机画面。本地可先复用 ROI 超时夹具。[通道和快捷键记录](kwin-candidate/ime-clipboard-dnd.md#observed-behavior) · [noVNC 残片](m3/vnc-damage/README.md) · [计时夹具](m0/novnc-measurement.md)
- **通知、托盘、门户和音频。** KWin 的通知和 tray、GTK 文件选择、KDE 截图与 ScreenCast 后端、授权/拒绝/取消/撤销及锁定停止仍需在来宾机验证。v5 补齐音量组件并实测 Plasma 滑块改变 PipeWire 音量。Windows 端实际听音与宿主传输仍待带音频通道的环境。本地可先维护应用触发与预期服务的用例表。[KWin 剩余服务](kwin-candidate/software-backend-acceptance.md#remaining-release-conditions) · [v5 音频](kwin-candidate/audio-v5.md)
- **ForgeOS 权限服务。** 最初候选安装时报既有权限库的 `systemd-tmpfiles` 转换警告。历史证据仅能确认包安装结束和服务处于 active。仍需在普通用户会话调用权限 API，核对允许、拒绝和文件权限。可先依据跨仓合同准备请求与读回项。[初始候选](kwin-candidate/README.md#limits-and-follow-up) · [视觉候选剩余门槛](kwin-candidate/visual-acceptance.md#remaining-gates)

## Ubuntu、ForgeOS、ForgeStore 和 CompatForge

- **ForgeOS 组合。** `main`（`c33d5d9`）本地树缺 KWin 包消费工具。候选 `origin/feature/ubuntu-app-support`（`361bed7`）包含 provider 合同更新（`d7c7903`）。本轮以 `git show` 提取 `361bed7:tools/install_forgedesktop_plasma.py` 和同提交的 `tools/forge_provider_contract.py`，用合成来源标识在临时目录顺序运行两配置的 `stage_repository_assets`、`create_bundle`、`validate_bundle` 和 `install_bundle`。23/24 个文件逐一读回，两种错误配置均被拒绝。发布仍需选定 ForgeOS 集成提交及独立审阅的发布收据和镜像。[生产入口](../../tools/build_plasma_bundle.py#L419) · [配置定义](../plans/2026-10-05-ubuntu-desktop-integration.md)
- **Ubuntu 依赖锁。** `361bed7:config/ubuntu/profile.json` 的 `runtimePackages` 为空。`361bed7:docs/ubuntu-package-readback-20261005.md` 有已装包读回，部分包仍缺对应可验证制品，许可和源码审计也未完成。ForgeDesktop 的名称清单和 ForgeOS 的版本、签名、依赖闭包及镜像收据要在同一配置组合验收。可先从仓内包清单和读回记录逐项比对。[Ubuntu 依赖](../../plasma/dependencies-ubuntu.json)
- **Ubuntu 首登和应用路径。** Dolphin、Konsole、ForgeStore、System Settings 的真实 desktop ID 有历史来宾机查询。本轮 Node 合成测试通过，包括找不到应用时不生成无效收藏。真实新用户首次登录的 Dock、KSycoca 刷新、旧用户收藏迁移和冷启动需独立证据。是否为存量用户改收藏需要该项产品决定及回滚方案。[首登和缓存约定](../plans/2026-10-05-ubuntu-desktop-integration.md#ubuntu-first-login-favorites)
- **三类交付后端。** ForgeStore `5adfa85:docs/evidence/ubuntu-20261005/ubuntu-market-v4-publication.json` 记录固定 `.deb` Kate 和 strict Snap Calculator 的 GUI 与 v4 发布。旧的 APT 提权/命名空间失败、Snap standby 可用性误报有纠正记录，见 ForgeOS `361bed7:docs/ubuntu-native-deployment-20261005.md` 及 ForgeStore `c99a670`。Flatpak 的 `org.gnome.texteditor` 两次达到 1800 秒后失败，仍待真实安装、KDE 启动、保存/重开、卸载、冷重启及回滚。Snap 的应用历史也缺持久化证据。本地可复用证据结构和核对已发布版本。Flatpak 失败证据为 `5adfa85:docs/evidence/ubuntu-20261005/flatpak-retry-timeout-readback.json`。[桌面端验收场景](../plans/2026-10-05-ubuntu-desktop-integration.md#window-capability-assessment-and-remaining-gates)
- **CompatForge 版本绑定。** ForgeDesktop 固定 provider `0.12.0`、合同 `2.0.0`、Linux x86_64、`cdd949b`。该提交在 CompatForge 的本地候选引用中可读，与本地 `main` 的 `dac1dcd` 不同源。本轮确认 8 份合同/向量和共享 Python 适配器与 `cdd949b` 逐字节一致。ForgeOS `361bed7` 的适配器和完整锁测试夹具同样一致。临时样本验证 CLI/v2 绑定、意图恢复和用户修改保留。实际发布需同时固定 CLI、daemon 和镜像的 exact commit。[固定合同](../../tools/compatforge-provider-lock-v1.json) · [预检](../provider-preflight-v1.md) · [同步测试](../../tools/tests/test_provider_preflight.py)
- **CompatForge 实际入口。** 旧 Linux 三应用 GUI 用例有记录，`cdd949b:docs/evidence/linux-applications/2026-09-29-shared-desktop-service.json` 的共享服务证据仍将实际 Plasma timer、用户初始化、菜单/Dock 图标分组、已选中文文件打开和应用保存、完整重启列入后续验收。需要图形用户的实际服务和绑定后的候选镜像。本地可先沿现有合成回执核对固定命令、用户文件冲突和缓存更新。Wine GDI 的 CJK 字体回退仍待样本。[服务配置](../../services/compatforge/forge-compatforge-desktop-sync.timer) · [桌面验收边界](../compatforge-desktop-integration.md#verification-boundary)
- **R-SDK / R-OS。** R-SDK 本地 `a34f582` 提供共享错误族和 `r-os.apps.list` 合同。ForgeDesktop 在适配器里映射错误类别。现有记录仍缺实际 R-OS Rust 生产端的端到端验证，适配器测试可在本地先复用。[预检说明](../provider-preflight-v1.md) · [错误映射](../../tools/forge_provider_contract.py#L25)

## 实验 Smithay、Qt Shell 和通知服务

- **M1/M2 已确认修复。** 早期 PAM 运行目录、DRM 设备选择、主平面像素格式和滚轮转发问题有修复后的真实 DRM 证据。静止指针目标、缓冲映射和修饰键焦点也有回归。LightDM 在实验 compositor 异常退出后重建 greeter。Qt Shell 经由 GIO 启动 Mousepad，shell 崩溃后 compositor、已有应用和未保存内容保留。多 GPU 自动发现和实验会话的通用设备选择仍待，当前会话脚本以候选 VM 的 `card1` 为默认值。[M1 故障与修正](m1/drm-validation.md#failures-found-and-corrected) · [M2 Shell 实测](m2/drm-acceptance.md) · [实验会话脚本](../../session/forge-session#L23)
- **显示。** 已纠正第二输出全屏遮挡主头 Shell、拔出迁移及已确认缩放在重启/重插时未恢复的候选缺陷。调试产物实测两头、150% 预览和 200% 恢复。仍有绝对指针映射偏向主头、硬件模式选取、仅支持整倍缩放的客户端、X11 每屏 HiDPI 和多头 IME 位置待验。可先复用 `nested_multi_smoke.sh`、`scale_smoke.sh` 和已有 DRM 夹具，现场需要受控 Linux 双输出及固定提交的候选产物。[显示候选](m3/display/README.md) · [显示和协议限制](m3/interoperability-checkpoint.md#artifact-and-remaining-gates)
- **输入、XWayland 和应用。** 已修复 IME 候选在窗口切换后残留、真实 Qt 弹出交互、原生分数缩放、XWayland 配置请求尺寸及服务重启后的对象缓存问题。历史样本覆盖原生 GTK/Qt 输入、中文/emoji 选区及 XWayland 进程重启。WineMine 真 DRM、原生 Qt/Electron 的更多真实输入、候选屏边、跨工具包文件拖放及正式 XWayland socket 授权仍待。Electron 的历史 VA-API 警告保留，已观察到窗口仍能显示和输入。可先复用输入、弹出和 XWayland 探针。真实 Wine 启动需 ForgeOS 的 `forge-appd` 策略。[输入回归](m3/input/README.md) · [DRM 输入](m3/drm-input-candidate.md) · [XWayland 和缩放](m3/interoperability-checkpoint.md) · [Electron 观察](m3/electron/README.md)
- **通知。** 已纠正中心权限缺口、最大合法快照过大和早期 D-Bus 授权失败后无法刷新。隔离来宾机实测越权请求被拒、标准发送/关闭/动作和 daemon 恢复。通知正文只在内存，daemon 崩溃后已看到空中心及新消息恢复。竞争通知 daemon、正常注销、完整无障碍/M3 服务仍待验证。若产品需要跨 daemon 崩溃保留历史，先决定保留范围和隐私策略，再改存储。Mousepad 的 gspell 和 AT-SPI 警告另有历史记录。[通知故障、修复和边界](m3/notifications/README.md) · [无障碍线索](m2/drm-acceptance.md#early-measurement-not-final-performance-acceptance)
- **StatusNotifier。** 菜单解析曾因 Qt 重载选错而崩溃，改用对应的解组读取并校验签名。隐藏项上限、菜单专用项回退和 shell 重启复用 Fcitx 菜单已有通过记录。纯 pixmap 图标、`DBusMenu` 动态更新和快捷键、菜单在多输出的定位以及远端动作失败反馈仍待。可以先用现有私有 D-Bus fixture 扩充具体用例。[托盘修复与剩余项](m3/tray/README.md)
- **实验会话的 M3 大项。** 实验策略模型具备锁相关状态，真实 PAM session lock、门户截图/ScreenCast、宿主剪贴板、音频与实用设置仍需独立实现/验收。是否继续投入这些功能取决于实验会话的产品定位。本地可复用已有接口和隔离夹具梳理服务。当前 KWin 路线按上游入口验收同类能力。[M3 设计](../plans/2026-09-27-daily-integration.md) · [主路线](../plans/2026-09-28-kwin-plasma-desktop-design.md)

## 基准、稳定性和交付

- **M0 基准和容量。** 已存 R-OS/XFCE 空闲采样。R-OS 后端、冷/热启动、相同交互和独立的 frame/noVNC 仍待。构建机曾因并行启动两个 4 GiB 来宾机耗尽资源，后续恢复了单来宾机。正式复验前应复核独立构建空间至少 30 GiB，以及运行同样的 2 vCPU、4 GiB、1280×800 软件渲染配置。本地可先回放历史测量并检查口径。[M0 基准](m0/baseline.md) · [资源故障](kwin-candidate/window-response-v4.md)
- **M5 数值。** v3 的 553.49 MiB、v3 软件后端的 444.76 MiB、v5 热重置的 461.26 MiB 都超过 400 MiB。v4 空闲 332.40 MiB / 0.067% 和 v5 新登录 323.10 MiB / 0.083% 满足各自 60 秒样本的 PSS/CPU 目标。热重置后的稳定/回收、同工作负载的 R-OS/XFCE 对照、帧与启动器仍待。门槛为 PSS ≤400 MiB、60 秒空闲 CPU ≤单核 5%、帧 P95 ≤33 ms、热启动器 P95 ≤100 ms，noVNC 延迟独立报告。一份合格的采样仍须按其数值核对各自门槛。[v3 历史样本](kwin-candidate/visual-acceptance.md#shutdown-and-performance-observations) · [v4](kwin-candidate/software-backend-acceptance.md) · [v5](kwin-candidate/audio-v5.md) · [门槛](../plans/native-desktop.md#measurable-gates)
- **M4、M5 和回滚。** 最终组合上的 GTK/Qt/Electron/Flatpak/XWayland/CompatForge 矩阵、数据跨重启、逐项异常恢复、八小时混合使用、二十次会话/重启、完整签名依赖和许可证、安装镜像及 XFCE 恢复流程仍待。实验会话历史七文件产物已被 ForgeOS 验证安装到离线夹具，清单明确标记 `releaseAudit: pending`。本地可先把测试矩阵、签名依赖/许可核对及回退顺序对上最新待发提交。默认切换是全部门槛通过后的交付决定。[历史原生包](m5/candidate-bundle.md) · [KWin 验收和回退](../plans/2026-09-28-kwin-plasma-desktop-design.md#ordered-validation-and-rollout)
- **验证环境。** 此工作树的 Python 测试入口为 `python3 -B -m unittest discover -s tools/tests -p 'test_*.py' -q`，本轮 102 项通过。另有 Rust 格式及离线 workspace 解析、20 个 shell 文件语法、QML/JavaScript 语法和 Aurorae SVG 转图检查。Linux Rust/CMake 运行测试沿用历史产物记录。初始候选记录有 ForgeOS Windows 原生测试路径和 Clippy 警告失败，v7 另有 Linux 通过记录。仍需用选定源码组合重跑 ForgeOS 门槛并记录结果。当前 ForgeDesktop 本地树无 CI 工作流文件。[初始候选失败](kwin-candidate/README.md#limits-and-follow-up) · [v7 验证](kwin-candidate/i18n-v7.md)
