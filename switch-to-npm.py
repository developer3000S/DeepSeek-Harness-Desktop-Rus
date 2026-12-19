#!/usr/bin/env python3
"""Скрипт перехода от pnpm к npm для DSH Desktop"""

import json
import os

# Путь к package.json
package_json_path = '/Volumes/HDD500Gb/Users/user/Documents/mybuild/GPT/DeepSeek-Harness-Desktop-Rus/package.json'

# Загрузить package.json
with open(package_json_path, 'r', encoding='utf-8') as f:
    package_json = json.load(f)

# Удалить поле packageManager
if 'packageManager' in package_json:
    del package_json['packageManager']
    print("Удалено поле 'packageManager' из package.json")

# Сохранить package.json без packageManager
with open(package_json_path, 'w', encoding='utf-8') as f:
    json.dump(package_json, f, indent=2, ensure_ascii=False)
    f.write('\n')
print("Сохранена новая версия package.json")

# Удалить pnpm-lock.yaml (если существует)
pnpm_lock_path = '/Volumes/HDD500Gb/Users/user/Documents/mybuild/GPT/DeepSeek-Harness-Desktop-Rus/pnpm-lock.yaml'
if os.path.exists(pnpm_lock_path):
    os.remove(pnpm_lock_path)
    print("Удален файл pnpm-lock.yaml")
else:
    print("Файл pnpm-lock.yaml не найден")

# Обновить зависимости Tauri до совместимых версий
package_json['dependencies']['@tauri-apps/api'] = '^2.13.0'
package_json['dependencies']['@tauri-apps/plugin-opener'] = '^2.7.3'
package_json['devDependencies']['@tauri-apps/cli'] = '^2.13.0'

# Сохранить обновлённый package.json
with open(package_json_path, 'w', encoding='utf-8') as f:
    json.dump(package_json, f, indent=2, ensure_ascii=False)
    f.write('\n')
print("Обновлены зависимости Tauri до совместимых версий")

print("\nДля завершения:")
print("1. Выполните: npm install --ignore-scripts")
print("2. Затем: npm run tauri build")
print("\nСкрипт успешно завершён!")
