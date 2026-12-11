#!/usr/bin/env python3
"""Report translation keys present in admin.en.yaml but missing in other locales.

Compares each admin.<locale>.yaml against admin.en.yaml in:
- packages/admin-ui-classic-bundle/translations/
- packages/workspace-bundle/translations/
- packages/catlyn/bundles/*Bundle/translations/

Prints missing keys per file and exits 0 (informational report).
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def extract_top_level_keys(path: Path) -> set[str]:
    """Extract top-level YAML mapping keys from a translation file."""
    keys: set[str] = set()
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line or line.startswith(('#', ' ', '\t', '-', '...')):
            continue
        m = re.match(r'^([^\s:#][^:]*?)\s*:', line)
        if m:
            key = m.group(1).strip().strip('"').strip("'")
            if key:
                keys.add(key)
    return keys


def find_translation_dirs() -> list[Path]:
    dirs = [
        ROOT / 'packages/admin-ui-classic-bundle/translations',
        ROOT / 'packages/workspace-bundle/translations',
    ]
    dirs.extend(sorted((ROOT / 'packages/catlyn/bundles').glob('*Bundle/translations')))
    return [d for d in dirs if d.is_dir()]


def main() -> int:
    total_missing = 0
    lines: list[str] = ['### Missing translation keys', '']

    for tdir in find_translation_dirs():
        en_file = tdir / 'admin.en.yaml'
        if not en_file.is_file():
            continue
        en_keys = extract_top_level_keys(en_file)
        rel_dir = tdir.relative_to(ROOT).as_posix()

        for locale_file in sorted(tdir.glob('admin.*.yaml')):
            if locale_file.name == 'admin.en.yaml':
                continue
            locale_keys = extract_top_level_keys(locale_file)
            missing = sorted(en_keys - locale_keys)
            if missing:
                total_missing += len(missing)
                lines.append(f'- `{rel_dir}/{locale_file.name}` ({len(missing)} missing): ' + ', '.join(f'`{k}`' for k in missing))

    if total_missing == 0:
        lines.append('All translation files have every key from `admin.en.yaml`.')

    print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    sys.exit(main())
