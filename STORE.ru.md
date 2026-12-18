# Microsoft Store Submission — DSH Desktop (Community)

This file is the Partner Center submission runbook. Package identity values are
committed in `src-tauri/gen/windows/`; do not edit them in Partner Center.

## Product identity

| Field | Value |
|---|---|
| Product type | MSIX or PWA App |
| Product name | `DSH Desktop (Community)` |
| Package Identity Name | `53660AlanM.DSHDesktopCommunity` |
| Package Identity Publisher | `CN=84AC3716-04E0-4D67-8951-0D3E51674CA0` |
| PublisherDisplayName | `AlanM.` |
| Package Family Name | `53660AlanM.DSHDesktopCommunity_909n0052ampem` |
| Store ID | `9NPC8QH171WF` |

## Listing copy

### English

**Name:** DSH Desktop (Community)

**Short description:**
Run DeepSeek Harness as a supervised native Windows app. Bundled Node.js, pinned
Harness runtime, local web UI and the Cordis plugin ecosystem — no terminal or
Node.js setup.

**Description:**
DSH Desktop is a community desktop packaging of the official DeepSeek Harness.
A Tauri 2 shell and a Rust sidecar start the unmodified Harness web UI on a
random loopback port with a bundled Node.js runtime.

Features:

- One-click native app: no terminal, no system Node.js installation.
- Supervised lifecycle: crash detection, bounded restarts, heartbeat recovery.
- Privacy defaults: session telemetry disabled, sanitized child environment.
- Zero desktop IPC in the Harness window.
- Cordis plugin ecosystem: install reviewed plugins from cordis.run.
- Presets, diagnostics export and issue reporting.

The Microsoft Store build is updated through the Microsoft Store. Plugins
installed in the Store build are restricted to the reviewed cordis.run list.

**Category:** Developer Tools > Development Tools / Productivity

**Search terms:** deepseek harness, dsh, cordis, ai agent, desktop harness

**Support contact:** https://dsharness.app/support/
**Website:** https://dsharness.app/windows/
**Privacy policy:** https://dsharness.app/privacy/

### Russian

**Name:** DSH Desktop (Community)

**Short description:**
Запускайте DeepSeek Harness как управляемое нативное приложение Windows. Встроенный Node.js, фиксированная версия
Harness runtime, локальный веб-интерфейс и экосистема плагинов Cordis — без терминала или Node.js.

**Description:**
DSH Desktop — это community-пакет рабочего стола официального DeepSeek Harness.
Tauri 2 shell и Rust sidecar запускают неизменённый Harness Web UI на случайном loopback порте с встроенным Node.js runtime.

Features:

- Однократное нативное приложение: без терминала, без системной установки Node.js.
- Контролируемый жизненный цикл: обнаружение аварий, ограниченные перезапуски, восстановление по сердечному ритму.
- Настройки приватности: телеметрия сессий отключена, санитизация среды дочерних процессов.
- Нулевой настольный IPC в окне Harness.
- Экосистема плагинов Cordis: установка проверенных плагинов с cordis.run.
- Предустановки, экспорт диагностики и сообщение о проблемах.

Приложение Microsoft Store обновляется через Microsoft Store; установка плагинов
разрешена только из проверенного списка cordis.run.

**Category:** Developer Tools > Development Tools / Productivity

**Search terms:** deepseek harness, dsh, cordis, ai agent, desktop harness

## Product declarations

- [x] This product incorporates generative AI features
- [ ] Non-Microsoft drivers or NT services

## Notes for certification

- The app starts the bundled Node.js runtime and the official Harness web UI
  automatically; no login is required to reach the settings/status UI.
- To test model features, configure an API endpoint in the Harness settings.
  If a test endpoint is unavailable, certification can verify launch, local
  server readiness, plugin listing, diagnostics export and clean uninstall.
- `dsharness://plugin/install` is registered by the MSIX manifest. Opening a
  valid link shows a confirmation dialog and never installs silently.
- No drivers or NT services are installed.

## Package upload

1. Verify the public Store URLs return HTML successfully:
   - `https://dsharness.app/windows/`
   - `https://dsharness.app/privacy/`
   - `https://dsharness.app/support/`
2. Run the `Release` workflow (`workflow_dispatch` or `v*` tag).
3. Download artifacts:
   - `dsh-desktop-store-msix-x64`
   - `dsh-desktop-store-msix-arm64`
4. Extract and upload the two `.msix` packages on the Packages page.
5. Do **not** upload the MSIX files to GitHub Releases; they are Store-only.

## Post-publish updates

- Bump the desktop version in the normal version files and tag a new release.
- Upload the new `.msix` packages to a new Partner Center submission.
- Do not enable the in-app updater in Store builds.