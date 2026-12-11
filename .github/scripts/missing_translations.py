#!/usr/bin/env python3
"""Report missing translation keys compared to admin.en.yaml."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def extract_keys(path: Path) -> list[str]:
    """Extract top-level translation keys from a flat YAML file."""
    keys = []
    for line in path.read_text(encoding='utf-8').splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith('#') or stripped == '---':
            continue
        m = re.match(r'^([^\s#][^:]*?)\s*:', line)
        if m and not line.startswith((' ', '\t')):
            key = m.group(1).strip().strip("'\"")
            keys.append(key)
    return keys


def find_translation_dirs() -> list[Path]:
    dirs = [
        ROOT / 'packages' / 'admin-ui-classic-bundle' / 'translations',
        ROOT / 'packages' / 'workspace-bundle' / 'translations',
    ]
    bundle_root = ROOT / 'packages' / 'catlyn' / 'bundles'
    if bundle_root.is_dir():
        for bundle in sorted(bundle_root.glob('*Bundle')):
            t_dir = bundle / 'translations'
            if t_dir.is_dir():
                dirs.append(t_dir)
    return [d for d in dirs if d.is_dir()]


def main() -> int:
    print('## Missing Translation Keys\n')
    any_missing = False

    for t_dir in find_translation_dirs():
        en_file = t_dir / 'admin.en.yaml'
        if not en_file.is_file():
            continue
        en_keys = set(extract_keys(en_file))
        rel_dir = t_dir.relative_to(ROOT).as_posix()

        locale_files = sorted(
            f for f in t_dir.glob('admin.*.yaml') if f.name != 'admin.en.yaml'
        )
        for loc_file in locale_files:
            loc_keys = set(extract_keys(loc_file))
            missing = sorted(en_keys - loc_keys)
            if missing:
                any_missing = True
                print(f'### `{rel_dir}/{loc_file.name}` ({len(missing)} missing)')
                for k in missing:
                    print(f'- `{k}`')
                print()

    if not any_missing:
        print('No missing translation keys found.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
