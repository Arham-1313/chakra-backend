#!/usr/bin/env python3
"""Fail when a pull request description leaves out its Summary or its Test plan."""

import os
import re
import sys

REQUIRED = ('Summary', 'Test plan')
MIN_CHARS = 20


def sections(body):
    """Map each level-two heading to its text, with HTML comments removed."""
    text = re.sub(r'<!--.*?-->', '', body or '', flags=re.S)
    found = {}
    current = None
    for line in text.splitlines():
        heading = re.match(r'^##\s+(.+?)\s*$', line)
        if heading:
            current = heading.group(1).strip().lower()
            found[current] = ''
        elif current is not None:
            found[current] += line + '\n'
    return found


def problems(body):
    found = sections(body)
    out = []
    for name in REQUIRED:
        content = found.get(name.lower())
        if content is None:
            out.append(f'The description has no "## {name}" section.')
        elif len(re.sub(r'\s+', '', content)) < MIN_CHARS:
            out.append(f'The "## {name}" section is empty or too short.')
    return out


def main():
    issues = problems(os.environ.get('PR_BODY', ''))
    for issue in issues:
        print(f'::error::{issue}')
    if issues:
        print('Fill in the sections from .github/PULL_REQUEST_TEMPLATE.md.')
        print('Then edit the description to rerun this check.')
        return 1
    print('The description has a Summary and a Test plan.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
