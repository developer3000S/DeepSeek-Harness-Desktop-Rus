#!/usr/bin/env python3
"""Replace pnpm commands with npm in GitHub Actions workflow files."""
import re, glob, sys

workflow_files = glob.glob(".github/workflows/*.yml")
print(f"Processing {len(workflow_files)} workflow files...")

for wf in workflow_files:
    with open(wf, 'r', encoding='utf-8') as f:
        content = f.read()
    original = content

    # 1. Remove pnpm/action-setup line entirely
    content = re.sub(r'^#\s*?uses:\s*pnpm/action-setup@.*$\n?', '', content, flags=re.MULTILINE)

    # 2. Replace `pnpm install --frozen-lockfile` with `npm ci`
    content = re.sub(r'pnpm install --frozen-lockfile', 'npm ci', content)

    # 3. Replace `pnpm tauri build` with `npm run tauri build`
    content = re.sub(r'pnpm tauri build\b', 'npm run tauri build', content)

    # 4. Replace all standalone `pnpm` commands followed by whitespace (but not in comments)
    # This catches: pnpm release:preflight, pnpm check, pnpm test, pnpm verify-*, pnpm runtime:all, etc.
    # We match pnpm as a whole word followed by space.
    content = re.sub(r'\b(pnpm)\b(?=\s)', 'npm run', content)

    # 5. Also handle case where pnpm is the first non-whitespace on a line (after indent)
    # Already covered by #4, but for completeness:
    # (no additional change)

    # Write back if changed
    if content != original:
        with open(wf, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  Updated: {wf}")
    else:
        print(f"  No changes: {wf}")

print("Done.")
