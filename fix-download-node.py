#!/usr/bin/env python3
"""Fix the ENOTEMPTY issue in scripts/download-node.ts"""

import re
from pathlib import Path

file_path = Path('/Volumes/HDD500Gb/Users/user/Documents/mybuild/GPT/DeepSeek-Harness-Desktop-Rus/scripts/download-node.ts')

# Read original content
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Find the section we need to replace
# We're replacing the mkdirSync + rmSync pattern around line 135-140
# Pattern:
# mkdirSync(runtimeDir, { recursive: true });
# mkdirSync(scratch, { recursive: true });
# rmSync(extractDir, { recursive: true, force: true });
# mkdirSync(extractDir, { recursive: true });

# New code with improved cleanup
fix_code = """mkdirSync(runtimeDir, { recursive: true });
mkdirSync(scratch, { recursive: true });

// --- WA: reliably clean extractDir even if previous run left residue ---
async function ensureClean(dir: string): Promise<void> {
  const attempts = [100, 200, 500, 1000];
  for (let i = 0; i < attempts.length; i++) {
    try {
      rmSync(dir, { recursive: true, force: true });
      return;
    } catch (e) {
      // On rare race (file being created/locked), wait and retry
      if (i === attempts.length - 1) throw e;
      await new Promise(r => setTimeout(r, attempts[i]));
    }
  }
}

await ensureClean(extractDir);
mkdirSync(extractDir, { recursive: true });"""

# Replace the specific section
# Look for: mkdirSync(runtimeDir, { recursive: true });
#           mkdirSync(scratch, { recursive: true });
#           rmSync(extractDir, { recursive: true, force: true });
#           mkdirSync(extractDir, { recursive: true });

old_pattern = re.compile(
    r'\\nmkdirSync\\(runtimeDir,\\s*\\{\\s*recursive:\\s*true\\s*\\}\\);\\n'
    r'mkdirSync\\(scratch,\\s*\\{\\s*recursive:\\s*true\\s*\\}\\);\\n'
    r'rmSync\\(extractDir,\\s*\\{\\s*recursive:\\s*true,\\s*force:\\s*true\\s*\\}\\);\\n'
    r'mkdirSync\\(extractDir,\\s*\\{\\s*recursive:\\s*true\\s*\\}\\);'
)

if old_pattern.search(content):
    content = old_pattern.sub(fix_code, content, count=1)
    print("Fixed the extractDir cleanup section")
else:
    # Try to find the extractDir rmSync and replace around it
    # Look for the line containing `rmSync(extractDir, { recursive: true, force: true });`
    # This might be slightly differently formatted
    rm_match = re.search(r'rmSync\\(extractDir,\\s*\\{\\s*recursive:\\s*true,\\s*force:\\s*true\\s*\\}\\);', content)
    if rm_match:
        # Find the two lines before it (mkdirSync for runtimeDir and scratch)
        before = content[:rm_match.start()]
        after = content[rm_match.end():]
        
        # Check if there are mkdirSync calls before
        if 'mkdirSync(runtimeDir' in before and 'mkdirSync(scratch' in before:
            # Remove the last two mkdirSync and the rmSync line
            # We need to be careful to preserve newlines
            # Find the start of the mkdirSync(runtimeDir line
            lines = before.split('\n')
            # Find index of last mkdirSync
            last_mkdir_idx = None
            for i, line in enumerate(lines):
                if 'mkdirSync(runtimeDir' in line:
                    last_mkdir_idx = i
                if 'mkdirSync(scratch' in line:
                    last_mkdir_idx = i
            
            if last_mkdir_idx is not None:
                # Keep everything up to last_mkdir_idx-1
                new_before = '\n'.join(lines[:last_mkdir_idx])
                # Insert fix_code
                new_content = new_before + '\n' + fix_code + '\n' + after
                content = new_content
                print("Fixed the extractDir cleanup section (alternative pattern)")
            else:
                print("ERROR: Could not find proper context")
        else:
            print("ERROR: Could not find mkdirSync calls before rmSync")
    else:
        print("ERROR: Could not find the exact rmSync pattern")

# Also need to wrap the extraction verification block in try/finally
# Look for: const actualSha256 = await sha256File(archive); ... if (actualSha256.toLowerCase()...) ... ok(`...`);

# Find the try block
# We want to wrap everything from after the sha256 check (including the if block and the try of tar) in try/finally

# Search for the end of the SHA-256 check and the start of the tar extraction
pattern2 = re.compile(
    r'const actualSha256 = await sha256File\\(archive\\);\\n'
    r'if \\(actualSha256\\.toLowerCase\\(\\) !== expectedSha256\\.toLowerCase\\(\\) \\) \\{\\n'
    r'  rmSync\\(archive, \\{ force: true \\}\\);\\n'
    r'  fail\\(`SHA-256 mismatch.*?}\\n'
    r'}\\n'
    r'\\n'
    r'info\\(`extracting.*?`\\);\\n'
    r'run\\("tar".*?`\\);\\n'
    r'\\n'
    r'const extracted = join\\(extractDir, dist\\.bin\\);\\n'
    r'if \\(!existsSync\\(extracted\\)\\) fail\\(`binary not found.*?`\\);\\n'
    r'copyFileSync\\(extracted, nodePath\\(\\)\\);\\n'
    r'if \\(process\\.platform !== "win32"\\) chmodSync\\(nodePath\\(\\), 0o755\\);\\n'
    r'\\n'
    r'// Verify the binary ...\\n'
    r'if \\(!skipProbe\\) \\{\\n'
    r'  const probe = spawnSync\\(nodePath\\(\\), \\["--version"\\], \\{ encoding: "utf8" \\}\\);\\n'
    r'  if \\(probe\\.status !== 0 \\|\\| !probe\\.stdout\\.includes\\(`v\${nodeRelease\\.version}`\\)\\) \\{\\n'
    r'    fail\\(`bundled node failed verification.*?`\\);\\n'
    r'  \\}\\n'
    r'} else \\{\\n'
    r'  info\\(`skipping node probe.*?`\\);\\n'
    r'}\\n'
    r'\\n'
    r'ok\\(`node v\${nodeRelease\\.version} ready at \${nodePath\\(\\)}`\\);'
)

# Replacement should wrap the whole thing in try/finally
new_block = r"""const actualSha256 = await sha256File(archive);
if (actualSha256.toLowerCase() !== expectedSha256.toLowerCase()) {
  // Drop the bad archive so the next run re-downloads instead of failing
  // on the poisoned cache again.
  rmSync(archive, { force: true });
  fail(`SHA-256 mismatch for ${dist.file}: expected ${expectedSha256}, got ${actualSha256} (cached archive removed; rerun to re-download)`);
}

try {
  info(`extracting ${dist.file}`);
  run("tar", ["-xf", archive, "-C", extractDir]);

  const extracted = join(extractDir, dist.bin);
  if (!existsSync(extracted)) fail(`binary not found in archive at ${dist.bin}`);
  copyFileSync(extracted, nodePath());
  if (process.platform !== "win32") chmodSync(nodePath(), 0o755);

  // Verify the binary actually runs when it targets the current host.
  if (!skipProbe) {
    const probe = spawnSync(nodePath(), ["--version"], { encoding: "utf8" });
    if (probe.status !== 0 || !probe.stdout.includes(`v${nodeRelease.version}`)) {
      fail(`bundled node failed verification: ${probe.stderr ?? probe.stdout}`);
    }
  } else {
    info(`skipping node probe for foreign arch ${archArg() ?? process.arch}`);
  }

  ok(`node v${nodeRelease.version} ready at ${nodePath()}`);
} finally {
  // --- WA: always clean the temporary extraction vestiges ---
  await ensureClean(extractDir);
}"""

if pattern2.search(content):
    content = pattern2.sub(new_block, content, count=1)
    print("Fixed the extraction block with try/finally")
else:
    print("NOTE: Could not find the exact extraction block pattern - it might have already been fixed or different format")

# Write the updated content back
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Script updated successfully")
