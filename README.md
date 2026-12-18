# DSH Desktop

Pack official DeepSeek Harness into native Windows / macOS / Linux applications, making Harness and its **plugin ecosystem** ready-to-use out of the box.
Not a fork: Harness comes with the package unchanged, desktop layer only handles lifecycle and security boundaries.

<p align="center">
  <img src="docs/screenshots/controller-zh-CN.png" alt="DSH Desktop Simplified Chinese Controller and Harness Window" width="960">
</p>

| Repository | [web-casa/DeepSeek-Harness-Desktop](https://github.com/web-casa/DeepSeek-Harness-Desktop) |
| Download | [Releases](https://github.com/web-casa/DeepSeek-Harness-Desktop/releases) |
| Official website | [dsharness.app](https://dsharness.app) |
| Plugin marketplace | [cordis.run](https://cordis.run) |
| Documentation | [Changelog](CHANGELOG.zh-CN.md) · [English changelog](CHANGELOG.md) · [Security](SECURITY.md) · [Forking](FORKING.md) · [Releasing](RELEASING.md) · [Agents](AGENTS.md) |
| Current version | v0.2.18 · Windows x64/ARM64 EXE/MSI · macOS x64/arm64 DMG · Linux x64/arm64 AppImage/DEB/RPM/Flatpak · [Snap Store officially released](https://snapcraft.io/dsh-desktop-community) · macOS signed/notarized · [English](README.en.md) |

> **macOS users**: Starting from v0.2.9, DMG uses Developer ID Application signing and passes Apple notarization, stapling, and Gatekeeper verification. Please download only from this repository's Releases; if the official installer is still blocked by Gatekeeper, keep diagnostic information and report via repository issue.

> **Windows users**: Before first run, please install the latest supported version matching the installer architecture. Uninstalled or outdated versions may cause startup errors, e.g. missing `VCRUNTIME140*.dll` or `MSVCP140*.dll`; please download only from Microsoft's official page.

| Platform | GitHub Release Installer Packages |
|---|---|
| Windows | Native x64 and ARM64: bilingual NSIS `*-setup.exe`, WiX `.msi` |
| macOS | arm64 and x64 `.dmg` |
| Linux | x64 and arm64 `.AppImage`, `.deb`, `.rpm`, `.flatpak` |

> **Linux Wayland (AppImage)**: v0.2.17 has compatibility issues on some newer KDE/Wayland + Mesa combinations: AppImage has mismatched Wayland, GLib/GIO, and `nghttp2` ABI libraries, and lacks its own declared GStreamer plugin directory. v0.2.18 now uses the host's desktop ABI libraries and bundles GStreamer plugins. New GTK startup hooks also retain explicit backend selection (default is still X11); therefore you can try:
>
> ```bash
> GDK_BACKEND=wayland ./<your-AppImage-file>.AppImage
> ```
>
> Fixed AppImage uses Ubuntu 22.04 (release build baseline) or newer as host desktop ABI baseline; older systems are not supported. This command is invalid for v0.2.17 as it forces X11; please upgrade to v0.2.18. If v0.2.18 still has issues, please cross-verify with same version `.deb`, `.rpm`, or `.flatpak` and attach desktop environment, GPU/driver info and sanitized stderr. Please do not delete `~/.dsh`.

Snap Store package **`dsh-desktop-community`** (title **DSH Desktop (Community)**) officially released, providing strictly sandboxed x64/arm64 native builds:

```bash
sudo snap install dsh-desktop-community
```

Snap stable channel version may be later than GitHub Release; can check [Snap Store page](https://snapcraft.io/dsh-desktop-community) before installation to confirm current version. Snap version is updated by Snap Store and `snapd`, does not enable in-app updates.

Each public installer package has a same-name `.sha256`. Microsoft Store x64/arm64 MSIX remains as standalone, unsigned Partner Center workflow artifact, will not mix into public Release; such packages are signed by the store and cannot be used as regular side-loaded packages.

WiX MSI name suffix `_en-US` or `_zh-CN` **only represents installer language**, not usable language for Desktop controller: both package controllers support Simplified Chinese and English. NSIS is an installer containing both Chinese and English resources, can be selected by system language or manually by user. Release pipeline verifies actual `ProductLanguage` of MSI on each native architecture to avoid language suffix becoming merely a filename declaration.

## Feature Overview

| | |
|---|---|
| 🔌 **Plugin ecosystem** | Cordis plugin ecosystem included with package; plugin marketplace browsing/searching/one-click installation; preset secure import/export; offline `.tgz` side-loading |
| 🔄 **Automatic updates** (Windows NSIS) | x64/ARM64 update packages each independently verified with embedded minisign public key; MSI, Microsoft Store, Snap, macOS and other Linux formats use their respective secure update paths |
| 💓 **Deadlock self-healing** | Heartbeat detection for Harness "alive but unresponsive" and automatic restart (backoff + limit) |
| 🛡️ **Security boundaries** | Harness window zero IPC permissions; desktop commands authorized only to local windows; environment sanitization |
| 🔒 **Default privacy settings** | Session telemetry disabled by default; child process environment sanitization (NODE_OPTIONS/loader injection keys, etc.) |
| 🧰 **Diagnostics and feedback** | One-click diagnostic zip export (best-effort sanitization), copy diagnostics, pre-filled issue reports; user explicitly enables to retain bounded local stderr/Desktop error evidence for one-time reproduction |
| 🪟 **Desktop experience** | Single instance, window state memory, automatic crash recovery, macOS close=hide; tray shows Harness real-time status safely opens controller/Harness, start/restart/stop; controller, tray and macOS menu can follow system language or manually select Simplified Chinese / English, window title syncs but product name remains DSH Desktop |

## ✨ Plugin Ecosystem

Harness's skills, tools, model routing, MCP, presets—**all are Cordis plugins**.

**Discovery**: Settings page "Resources" one-click open plugin marketplace [cordis.run](https://cordis.run).

**Installation**: Settings page "Plugins (user install)" enter npm package name to install/uninstall. Installation reuses official `dsh plugin --profile web add`; uninstall first precisely pre-disable target, then use package pnpm to disable lifecycle script and directly remove, avoiding upstream global reconcile accidentally enabling another pending marketplace plugin. CLI and pnpm both included with package (**no system pnpm needed**), with real-time logs and cancel (entire node → dsh/pnpm process tree cleaned up).

From cordis.run plugin details page click "Install to desktop version" will invoke desktop version via `dsharness://plugin/install?v=1&name=<package name>&source=<plugin page>`; desktop version strictly validates protocol on Rust side after, only locates link to corresponding marketplace slug, re-pulls details, verifies current `entryRevision` and nested source, then user confirms installation (old desktop version or unsupported marketplace page can still copy package name and paste to install). Command-line equivalent path (advanced usage):

```bash
# macOS
DSH_HOME="<diagnostic page dshHome>" node "/Applications/DSH Desktop.app/Contents/Resources/runtime/harness/node_modules/@deepseek-ai/dsh/lib/bin.js" plugin --profile web add <package name>
# Windows PowerShell
$env:DSH_HOME="<diagnostic page dshHome>"; node "<installation directory>\runtime\harness\node_modules\@deepseek-ai\dsh\lib\bin.js" plugin --profile web add <package name>
```

Plugins installed to `<dshHome>/profiles/web/` (user data directory, not installation directory), take effect after application "restarts Harness".

If upgrade interrupted or plugin files manually deleted, controller will only read-check Web profile drift where "package.json still declares but direct entry is missing". It never automatically modifies user configuration; only when can prove it's simple `cordis.patch.yml` entry for unenabled package with no custom config will it show item-by-item preview and request confirmation before removing that entry. Enabled bundle, symlink, complex YAML and other uncertain states only reported, left to Harness security recovery process or user manual handling.

### Detailed Diagnostics (Active Enable)

Controller defaults only persist lifecycle facts. When encountering issues needing more complete error clues, can enable **detailed diagnostics**, restart Harness and reproduce. During enablement, Desktop only records locally sanitized and bounded Harness/plugin stderr and Desktop's own errors; will not record Harness stdout, sessions, prompts, or workspace files, nor upload any data. Only when you explicitly choose to export diagnostic zip will these records enter the compressed package. After issue diagnosis is complete, please close this mode, and use "clear detailed logs" when no longer need to export package; stderr may still contain sensitive information, please check item by item before sharing.

**Presets** (.dshpreset): package a set of plugin lines into shareable agent configuration. Settings page provides secure import/export/delete—path/symlink/quota/key scan → two-stage confirmation → atomic install to `<dshHome>/.agent-presets/`, Harness settings page immediately visible. Settings page also periodically verifies preset root health: damaged (missing/unreadable/empty `agent.cordis.yml`, upstream rejects mounting), unsafe (symlinks etc. upstream skips but occupy id entries), missing metadata (`preset.yml`) immediately visible and deletable. Before deleting preset, please note: desktop layer directly removes directory, does not clean Harness default preset settings—if deleting current default preset, need to select default in Harness settings, otherwise next session may fail to start.

> ⚠️ **Trust model**: Plugins and presets run within Harness process, same permissions as Agent. Desktop validation intercepts malicious constructed packages, cannot intercept trusted packages with harmful content—only install from trusted sources. See [SECURITY.md](SECURITY.md).

## Architecture

```
Tauri 2 shell
 ├─ bootstrap window: local Svelte UI · limited desktop IPC (ACL authorization)
 └─ harness window: http://127.0.0.1:<random port> · original Harness Web UI · zero IPC
        │ NDJSON (stdin/stdout)
dsh-sidecar (Rust, no heavy dependencies)
 ├─ start/stop/restart · readiness · dead man's switch heartbeat · tree cleanup
 └─ Unix process group / Windows Job Object
        │
Built-in Node 24 + @deepseek-ai/dsh (pinned version)
 └─ node lib/bin.js web --host 127.0.0.1 --port 0 · DSH_HOME and CLI isolated
```

## Core Principles

1. **No fork**: only pin `@deepseek-ai/dsh`, upstream release = change version number + CI smoke test.
2. **Don't change Web UI**: directly load original UI, `--port 0` + readiness line is handshake protocol.
3. **Security boundaries**: harness window capability is empty set; desktop commands authorized only to bootstrap via app ACL.
4. **Single source of truth for version**: `runtime/runtime-manifest.json`.

## Development

```bash
pnpm install && pnpm check && pnpm check:scripts   # dependencies + type checking
pnpm runtime:all && pnpm runtime:verify           # prepare runtime + end-to-end smoke test
pnpm test:scripts && pnpm test:frontend           # scripts + frontend security logic unit tests (zero dependencies)
pnpm tauri dev                                    # desktop development mode
```

### cordis.run local fixture (market testing)

Before true API goes live, can use repository's built-in fixture to test marketplace functionality (data contracts consistent with real API: nested `source`, `{zh,en}` descriptions, cursor pagination fields `page.cursor/hasMore/limit` + `count`, ETag/304 and JSON 404 errors):

```bash
node tools/cordis-fixture/fixture-server.mjs
# After outputting port, set in another terminal and start desktop debug build:
CORDIS_RUN_API=http://127.0.0.1:<port>/api/v1 pnpm tauri dev
```

Marketplace installation only accepts verifiable npm nested source; Desktop re-checks details modification, disables build scripts, verifies lockfile integrity, and keeps plugins as "pending". Installation doesn't auto-enable, need to explicitly click **Activate** in plugin list, then restart Harness.

### cordis.run production smoke (read-only)

Before each Cordis backend deployment or Desktop release, run following mutation-free verification:

```bash
pnpm verify:cordis-preset
pnpm verify:cordis-market
```

Second command fixes request `platform=desktop`, requires direct JSON, ETag/304 and JSON 404.
After verified public entries exist, can additionally verify its nested source / integrity / engine wire shape (still not installing):

```bash
CORDIS_MARKET_PROBE_SLUG=<reviewed-public-slug> pnpm verify:cordis-market
```

Microsoft Store build requires plugins to simultaneously pass production API's real-time installation gateway and `src-tauri/store-curated-plugins.json` local audit snapshot; snapshot is not offline installation authorization, production probe also doesn't equal Store allowlist permission.

> `~/.cargo` not writable: `export CARGO_HOME=<repo>/.tmp/cargo-home`.

### Quality Gates

| Layer | Gate |
|---|---|
| Frontend | `tsc --noEmit` + `svelte-check` 0 error |
| Rust | `cargo nextest` (sidecar & Tauri, Windows host also runs) · llvm-cov ≥50%/55% · `clippy -D warnings` |
| Supply chain | `cargo deny` · `cargo vet --locked` (70 full audit + 2 delta + baseline exemption) · `npm audit`/`pnpm audit` block high |
| Security scan | CodeQL (rust/js-ts/actions) · Dependency Review (automatically switch lock file gate if Graph unavailable) |
| Installation package | 7 open formats, 16 open installer packages unified `verify-bundle` + Windows/macOS `verify-signing` (fail-closed) + SHA-256 per package |
| Release | 5 minute load soak · updater artifacts and `latest.json` |

### Directory Structure

```
crates/dsh-sidecar/   Rust supervisor          runtime/    pin + lock + whitelist
scripts/              build/mock/verification scripts     src/       Svelte frontend
src-tauri/            Tauri shell (state machine/ACL/preset boundaries)
deny.toml + supply-chain/   supply chain strategy and audit     .github/workflows/   CI
```

## Release and Version

- CI: push/PR run quality gates + three platform smoke tests; tag `v*` triggers six **native** build targets (Windows x64/ARM64, macOS x64/arm64, Linux x64/arm64) and Store MSIX x64/arm64, then complete asset manifest gate creates draft release, generates and verifies `latest.json`, only then automatically publishes Release. Independent Snap workflow also natively builds x64/arm64 strictly sandboxed package from same source: first verify local DEB, then verify re-packaged Snap, its deep links and persistent launcher, candidate uploads still require explicit protected environment authorization. Each lane simultaneously verifies Node, Rust host triple and target architecture; Windows on ARM adds x64 compatibility install smoke, don't mistake it for native build.
- Microsoft Store: `v*` tag simultaneously builds x64/arm64 MSIX (`build-msix` job, Store mode disables in-app updates and limits plugins to cordis.run audit list). MSIX artifacts downloaded as workflow artifact then uploaded to Partner Center, not published to GitHub Release.
- Harness upgrade follows [AGENTS.md](AGENTS.md) "launch contract" list; release process see [RELEASING.md](RELEASING.md).
- Current release version: v0.2.18; includes six native build targets, Windows x64/ARM64 installer packages with Chinese/English MSI, macOS Developer ID signed/notarized, AppImage Wayland/GLib/GIO compatibility fix, Cordis v4 marketplace contract, diagnostic resilience and secure plugin recovery, and officially released strict Snap x64/arm64 Store channel. Historical v0.2.13 filename `_en-US` only indicates its installer language was English.
- Known limitations: Windows GitHub installer not yet configured for Authenticode, may trigger SmartScreen; in-app updates only accept payloads fully matching current CPU architecture and NSIS installer method; MSI won't automatically switch to NSIS; macOS still awaits 'notarization after updater archive + native upgrade smoke' closed loop; Linux packages currently protected by SHA-256, no independent software repository signing yet.
- License: MIT; included Harness and all dependencies' LICENSE attached to package at `runtime/harness/licenses/`.