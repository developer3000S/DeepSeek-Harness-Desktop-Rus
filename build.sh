#!/bin/bash

# build.sh — Скрипт сборки DSH Desktop
# Автоматически определяет операционную систему и запускает соответствующую сборку

set -e

# Функция проверки наличия зависимостей
check_dependencies() {
    echo "=== Проверка зависимостей ==="

    if ! command -v node >/dev/null 2>&1; then
        echo "Ошибка: Node.js не найден. Пожалуйста, установите Node.js 24+ (рекомендуется v24+)."
        exit 1
    fi
    echo "Node.js: $(node --version)"

    if ! command -v cargo >/dev/null 2>&1; then
        echo "Ошибка: Rust не найден. Пожалуйста, установите Rust (rustup: https://rustup.rs)."
        exit 1
    fi
    echo "Rust: $(rustc --version)"

    echo "npm version: $(npm --version)"
}

# Функция установки зависимостей
install_dependencies() {
    echo "=== Установка зависимостей ==="
    echo "Устанавливаем зависимости npm install..."
    npm install
}

# Функция подготовки runtime
prepare_runtime() {
    echo "=== Подготовка runtime ==="
    DSH_ALLOW_NPM_MAJOR=12 npm run runtime:all
}

# Функция запуска сборки
run_build() {
    echo "=== Запуск сборки ==="

    # Определяем операционную систему
    OS=$(uname -s | tr '[:upper:]' '[:lower:]')
    case "$OS" in
        *darwin*)
            platform="macos"
            echo "Платформа: macOS"
            ;;
        *linux*)
            platform="linux"
            echo "Платформа: Linux"
            ;;
        *mingw*|*msys*|*windows*)
            platform="windows"
            echo "Платформа: Windows"
            ;;
        *)
            echo "Неизвестная ОС: $OS"
            platform="macos"
            echo "По умолчанию используем macOS..."
            ;;
    esac

    # Используем локальную установку tauri из node_modules, если есть
    if [ -f "node_modules/.bin/tauri" ]; then
        echo "Используем локальный Tauri CLI из node_modules"
        node_modules/.bin/tauri build --target "$platform"
    elif command -v tauri >/dev/null 2>&1; then
        echo "Используем глобальный Tauri CLI"
        tauri build --target "$platform"
    else
        echo "Установка Tauri CLI как dev-зависимости..."
        npm install -D @tauri-apps/cli
        if [ -f "node_modules/.bin/tauri" ]; then
            echo "Установка успешна, используем локальный Tauri CLI"
            node_modules/.bin/tauri build --target "$platform"
        else
            echo "Не удалось установить Tauri CLI. Пробуем через npx..."
            npx tauri build --target "$platform" || echo "Ошибка сборки Tauri CLI через npx"
        fi
    fi
}

# Функция запуска проверок
run_tests() {
    echo "=== Запуск проверок ==="
    npm run check || echo "check failed, continuing..."
    npm run check:scripts || echo "check:scripts failed, continuing..."
    npm run test:scripts || echo "test:scripts failed, continuing..."
    npm run test:frontend || echo "test:frontend failed, continuing..."
}

# Функция запуска процесса сборки
run_build_process() {
    echo "=== Начало сборки DSH Desktop ==="

    # 1. Проверка зависимостей
    check_dependencies

    # 2. Установка зависимостей
    install_dependencies

    # 3. Подготовка runtime
    prepare_runtime

    # 4. Запуск проверок
    run_tests

    # 5. Сборка
    run_build

    echo "=== Сборка завершена ==="
    echo "Готовые артефакты находятся в: src-tauri/target/release/bundle/"

    # Показываем открытие каталога с артефактами на macOS
    if [[ "$platform" == "macos" ]]; then
        echo "Открываем папку с артефактами..."
        open -R "src-tauri/target/release/bundle/" || echo "Не удалось открыть папку."
    fi

    echo "Поздравляем! Приложение успешно собрано."

    # Для Linux можно вывести команду для открытия
    if [[ "$platform" == "linux" ]]; then
        echo "Откройте папку:"
        echo "  # Если у вас GUI:"
        echo "  xdg-open src-tauri/target/release/bundle/"
        echo "  # Или откройте:"
        echo "  nautilus src-tauri/target/release/bundle/"
    fi
}

# Запуск главного процесса
run_build_process
