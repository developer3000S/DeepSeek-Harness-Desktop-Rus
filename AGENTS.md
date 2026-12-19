# AGENTS.md — DSH Desktop

Контекстная база для AI-агентов (codex/claude и др.). Сначала прочитайте этот файл, затем README.md.

## Суть проекта

Tauri 2 shell + Rust `dsh-sidecar` супервайзер + встроенный Node 24 запускают официальный DeepSeek
Harness (`@deepseek-ai/dsh`, **не форк**, зафиксированная версия). Оболочка рабочего стола отвечает только за жизненный цикл:
Tauri управляет окном/трей, sidecar управляет деревом процессов Harness, Web UI Harness загружается как есть.

## Независимые инварианты безопасности

- harness окно capability пустое; удалённый webview **нулевой IPC**, а навигация разрешает
  только перехваченный при готовности origin (`same_origin`, см. `harness/mod.rs`).
- Команды рабочего стола проходят через app ACL (`src-tauri/build.rs` AppManifest), только bootstrap авторизован.
- Внешняя deep link (`dsharness://plugin/install`) создаёт только «запрос установки на подтверждение»,
  ни в коем случае не устанавливается молча; протокол/имя пакета/источник полностью перепроверяются
  на стороне Rust перед попаданием в UI.
- `DSH_HOME` 0700, отказ от символических ссылок; `withGlobalTauri: false` + CSP.
- Гарантия дерева процессов: unix группа процессов + sigaction; Windows Job Object + скрытая консоль
  корректное завершение CTRL_C (`platform.rs`). Любые изменения не должны ослаблять это.
- **Нулевой инвариант символических ссылок ограничен областью**: поддеревья
  `src-tauri/resources/runtime/harness` и `runtime/harness` внутри установочного пакета должны быть полностью
  материализованы (`materialize.ts` + `check-runtime-links.ts` утверждения). Системные ссылки самого
  frameworks .app на macOS не входят в это.
- Контракт протокола NDJSON и золотые тесты (`ndjson_golden_events`) изменяются вместе: при изменении
  структуры события необходимо одновременно обновить sidecar, Tauri `apply_state_event`, `verify-runtime.ts` — все три стороны.

## Единый источник истины для версий (при изменении версии обязательно синхронно обновить все)

| Файл | Содержимое |
|---|---|
| `runtime/runtime-manifest.json` | версии desktop/harness/node/sidecar + nodeSha256 (6 платформ) |
| `package.json` (корневой) | версия desktop |
| `src-tauri/Cargo.toml` / `tauri.conf.json` | версия desktop + фиксация версии зависимости `dsh-sidecar` (синхронизируется с crates/dsh-sidecar; cargo-deny wildcards=deny требует непустую версию) |
| `crates/dsh-sidecar/Cargo.toml` | версия sidecar |
| `runtime/package.json` + `package-lock.json` | фиксация harness (`npm install` обновляет lock-файл) |
| `.nvmrc` | Node для CI-скриптов (== manifest.nodeVersion) |
| `snap/snapcraft.yaml` | версия пакета Snap Store (== desktopVersion) |

`scripts/lib/node-distribution.ts` — это сгенерированный из manifest белый список
путей загрузки, а не второй источник истины для версий; при обновлении Node выполните
`npm run runtime:node:generate` и зафиксируйте результат в репозитории.
`release:preflight` отклонит несинхронизированные сгенерированные файлы.

Пакет Snap может собираться только из локального DEB-входа, сгенерированного тем же
нативным job из текущего checkout и прошедшего `verify-bundle --bundle deb`;
запрещено скачивать или переупаковывать артефакты GitHub Release. Скрипт
`snap/bin/launch-dsh-desktop` обязан безусловно закреплять `DSH_HOME` и каталоги
данных XDG в `$SNAP_USER_COMMON` и очищать `DSH_RUNTIME_DIR`; запрещено ради удобства
отладки ослаблять `classic`, `devmode`, `home` или `removable-media`.

Источник part для Snap должен быть локальным входом внутри текущего checkout;
запрещено заново вводить `extensions: [gnome]`, который тянет изменяемые Git-ветки
на этапе сборки. Интеграция GNOME/WebKit/GPU во время выполнения использует
локальный command-chain relay с проверенными определениями и подписанные Store-ом
content-провайдеры `gnome-46-2404` / `mesa-2404`; при их изменении необходимо
одновременно обновить `scripts/lib/snap.ts`, тесты определений и верификатор
финального пакета.

Перед релизом обязательно выполняйте `npm run release:preflight` (при отправке тега
CI также запускает его и выполняет привязку тега).

## Контракт запуска Harness при обновлении (обязателен к прочтению перед bump pin)

Контракт запуска DSH CLI эволюционирует вместе с версиями; в аналогичных проектах
сообщества это уже вызывало реальные проблемы (например, более новые версии требуют
`--expose-internals`; README может отставать от реализации — не доверяйте ему слепо).
При обновлении harness:

1. обновите pin в `runtime/package.json` + выполните `npm install` для обновления
   lock + manifest.harnessVersion;
2. сверьте контракт с новыми `dsh --help` / `dsh web --help` и зафиксируйте изменения
   (базовая линия текущей фиксации 0.1.1-rc.2: `web` = псевдоним `--profile web`;
   флаги только `--host`/`--port`/`--trusted-host`/`--no-open` (при запуске Desktop
   обязательно явно указывать `--no-open`, чтобы upstream не поднимал системный
   браузер); **нет** `--expose-internals`/`--use-system-ca`; MARKER строки готовности —
   `dsh web: http://127.0.0.1:`; любое непустое `DSH_TELEMETRY_DISABLED` отключает
   телеметрию сессии);
3. при изменении контракта синхронизируйте три стороны: MARKER `extract_local_url`
   в sidecar, аргументы `start_harness` в Tauri, smoke-утверждения в `verify-runtime.ts`;
4. полный smoke-прогон (`verify-runtime` + `verify-heartbeat`) + проверка golden-тестов.

Тот же чек-лист обязателен для сверки **контракта подкоманд плагинов и предустановок**
(после обновления):

- сверьте `dsh plugin --profile <name> <args...>` с новой версией (requiredOption
  --profile, аргументы передаются в pnpm как есть, `spawnSync("pnpm", {shell: win32,
  cwd: profiles/<name>})`, артефакты initProfile: package.json/cordis.patch.yml/
  pnpm-workspace.yaml(nodeLinker:hoisted), семантика `dsh.profile.bundles` в
  reconcilePlugins). При изменениях синхронизируйте комментарии в `src-tauri/src/plugins.rs`,
  утверждения `scripts/verify-plugins.ts` и обязательные файлы `verify-bundle.ts`;
- если upstream добавит входы импорта/экспорта архивов `.dshpreset` (или изменит
  семантику корня `.agent-presets`), обязательно пересмотрите границы предустановок
  оболочки (`src-tauri/src/preset.rs`) — в текущей версии 0.1.1-rc.2 нет архивных
  входов, импорт/экспорт оболочки — единственный путь записи в корень предустановок,
  а проверка здоровья оболочки (validate_user_presets) охватывает все источники этого
  корня. Известные семантические различия (намеренные, пересматриваются по мере
  развития upstream): состояние Broken в оболочке определяется только по
  отсутствию/нечитаемости/пустоте agent.cordis.yml (YAML-парсинг заново не
  реализуется — читаемый, но некорректный файл всё равно помечается broken самим
  upstream roster); удаление предустановки в оболочке напрямую удаляет каталог, не
  очищая `settings.default`/постоянное монтирование upstream — UI уже подсказывает
  выбрать другую предустановку по умолчанию; удаление/экспорт/импорт запрещены для
  путей, где корень `.agent-presets` является символической ссылкой.

Ignore-правила Dependabot для harness не действуют на security updates: если придёт
security PR для `@deepseek-ai/dsh` (изменяющий только pin+lock, без manifest),
обязательно дополните его по этому чек-листу (manifest + lock + полный smoke) и
только потом объединяйте — assertion version-drift в CI автоматически заблокирует
неполное слияние.

## Пороги обновления зависимостей (TypeScript и др.)

- **TypeScript можно обновлять только вручную через major**: TS 7 (tsgo) выходит за пределы поддержки svelte-check
  (peer `^5 || ^6`); Dependabot уже игнорирует `semver-major`, перед обновлением нужно явно проверить
  объявление peer-директив в svelte-check. Обновления безопасности не подчиняются ignore, полученные TS
  security PR оцениваются вручную согласно этому порогу.
- **При TS ≥ 6 зависимость `src/vite-env.d.ts`**（`/// <reference types="vite/client" />`）：
  `noUncheckedSideEffectImports` включается по умолчанию с TS 6.0, его отсутствие приводит к ошибке TS2882
  из-за CSS-бокурского импорта (причина PR #1).
- После обновления обязательно выполните: `npm run check && npm run check:scripts && npm run build`.

## Запретный список

- **Не меняем Harness Web UI / код апстрима**; только pin npm-пакетов.
- `scripts/` — ноль npm-зависимостей (Node 24 нативный TS), новые скрипты сначала проходят
  `npm run check:scripts` (`tsconfig.scripts.json`, strict).
- Не обходите whitelist `strict-allow-scripts` в `runtime/.npmrc`; новые зависимости с
  установкой скриптами должны сначала пройти аудит.
- Скрипты скачивания должны иметь SHA-256 проверку (по образцу `download-node.ts`).
- Не копируем зависимости через symlink; всегда используем `materialize`.
- В продакшн-коде запрещены unwrap/expect/panic (clippy deny; тестовые модули — исключение).

## Карта ключевых файлов

- `crates/dsh-sidecar/src/main.rs` — цикл супервизии, NDJSON, сигналы, обрезка строк
- `crates/dsh-sidecar/src/platform.rs` — unix-процессные группы / Windows Job+консоль
- `src-tauri/src/harness/mod.rs` — стейт-машина (чистая функция `apply_state_event`),
  жизненный цикл sidecar, `publish_snapshot` единый канал публикации, `request_restart`
- `src-tauri/src/tray.rs` — трей (`tray_available` двухуровневая стратегия)
- `src-tauri/src/commands.rs` — ACL-защищённые IPC-команды
- `src-tauri/src/deep_link.rs` — разбор протокола `dsharness://plugin/install`,
  слот ожидающих подтверждения, диспетчеризация событий (cold/hot запуск)
- `scripts/lib/materialize.ts` — материализатор (жёсткие ссылки + корневые ограничения)
- `scripts/verify-bundle.ts` / `checksums.ts` — утверждения содержимого и хешей установочного пакета

## Команды проверки (после изменений нужно выполнять соответствующие)

```bash
npm run check && npm run check:scripts          # frontend + script types
npm run test:scripts && npm run test:frontend   # scripts + frontend security logic unit tests
cargo nextest run --manifest-path crates/dsh-sidecar/Cargo.toml
cargo nextest run --manifest-path src-tauri/Cargo.toml
cargo llvm-cov nextest --manifest-path crates/dsh-sidecar/Cargo.toml --fail-under-lines 50
cargo llvm-cov nextest --manifest-path src-tauri/Cargo.toml --fail-under-lines 55
cargo fmt --check --manifest-path <crate> && cargo clippy --manifest-path <crate> --all-targets -- -D warnings
cargo deny --manifest-path <crate> check && cargo vet --locked
node scripts/verify-runtime.ts            # smoke test (including --runtime-dir relocation)
node scripts/verify-bundle.ts --self-test
npm run release:preflight
```

## Чек-лист для code review

1. Новые изменения состояния прошли через `publish_snapshot` (трей/UI не устарели)?
2. Новые операции с процессами сохраняют гарантию очистки дерева (EOF/сигналы/Job Object — три пути)?
3. Новые IPC/команды авторизованы в ACL + capability?
4. Изменения в deep-link синхронизированы с версией протокола `deep_link.rs`, контрактом рынка и тестами?
5. Все поля версии синхронизированы?
6. Поставка: новые зависимости (Rust/npm) прошли deny/vet/whitelist?
7. Утверждения содержимого установочного пакета нуждаются в обновлении (новые обязательные файлы / запрещённый диапазон ссылок)?
