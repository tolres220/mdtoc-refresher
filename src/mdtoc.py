'''Refresh a Markdown table of contents between marker comments.'''

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

DEFAULT_START = '<!-- toc -->'
DEFAULT_END = '<!-- tocstop -->'
HEADING_RE = re.compile(r'^(#{1,6})[ ]+(.+?)[ ]*#*[ ]*$')


class TocError(Exception):
    '''Raised when the document cannot be refreshed.'''


@dataclass(frozen=True)
class Heading:
    level: int
    text: str
    slug: str
    line_no: int


@dataclass(frozen=True)
class TocResult:
    changed: bool
    updated: str
    headings: tuple[Heading, ...]
    start_line: int
    end_line: int


def clean_heading_text(raw: str) -> str:
    text = raw.replace('`', '').replace('*', '').replace('_', '')
    return ' '.join(text.split())


def slugify(text: str) -> str:
    lowered = re.sub(r'[^a-z0-9]+', '-', text.lower())
    return lowered.strip('-') or 'section'


def _unique_slug(base: str, used: dict[str, int]) -> str:
    count = used.get(base, 0)
    used[base] = count + 1
    if count == 0:
        return base
    return f'{base}-{count}'


def parse_headings(text: str, max_level: int = 3) -> list[Heading]:
    if not 1 <= max_level <= 6:
        raise ValueError('max_level must be between 1 and 6')
    headings: list[Heading] = []
    used: dict[str, int] = {}
    in_fence = False
    fence_marker = ''
    for line_no, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if stripped.startswith('```') or stripped.startswith('~~~'):
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ''
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if match is None:
            continue
        level = len(match.group(1))
        if level > max_level:
            continue
        heading_text = clean_heading_text(match.group(2))
        if not heading_text:
            continue
        slug = _unique_slug(slugify(heading_text), used)
        headings.append(Heading(level, heading_text, slug, line_no))
    return headings


def build_toc_body(headings: Sequence[Heading]) -> list[str]:
    body: list[str] = []
    for heading in headings:
        indent = '  ' * (heading.level - 1)
        body.append(f'{indent}- [{heading.text}](#{heading.slug})')
    return body


def _find_marker(lines: Sequence[str], marker: str) -> int:
    for index, line in enumerate(lines):
        if line.strip() == marker:
            return index
    raise TocError(f'missing marker: {marker}')


def refresh_toc(
    text: str,
    *,
    start_marker: str = DEFAULT_START,
    end_marker: str = DEFAULT_END,
    max_level: int = 3,
) -> TocResult:
    lines = text.splitlines()
    start_line = _find_marker(lines, start_marker)
    end_line = _find_marker(lines, end_marker)
    if start_line >= end_line:
        raise TocError('start marker must appear before end marker')
    headings = parse_headings(text, max_level=max_level)
    body = build_toc_body(headings)
    new_lines = lines[:start_line + 1] + body + lines[end_line:]
    updated = chr(10).join(new_lines)
    if text.endswith(chr(10)):
        updated += chr(10)
    return TocResult(updated != text, updated, tuple(headings), start_line, end_line)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='mdtoc',
        description='Refresh a Markdown table of contents between marker comments.',
    )
    parser.add_argument('path', type=Path, help='Markdown file to inspect')
    parser.add_argument('--check', action='store_true', help='Exit 1 when the block is stale')
    parser.add_argument('--max-level', type=int, default=3, choices=(1, 2, 3, 4, 5, 6), metavar='N')
    parser.add_argument('--start-marker', default=DEFAULT_START, help='Opening marker line')
    parser.add_argument('--end-marker', default=DEFAULT_END, help='Closing marker line')
    parser.add_argument('--quiet', action='store_true', help='Suppress success messages')
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        original = args.path.read_text(encoding='utf-8')
    except OSError as exc:
        print(f'mdtoc: {exc}', file=sys.stderr)
        return 2
    try:
        result = refresh_toc(
            original,
            start_marker=args.start_marker,
            end_marker=args.end_marker,
            max_level=args.max_level,
        )
    except (TocError, ValueError) as exc:
        print(f'mdtoc: {exc}', file=sys.stderr)
        return 2
    if args.check:
        if result.changed:
            if not args.quiet:
                print(f'{args.path}: table of contents is stale')
            return 1
        if not args.quiet:
            print(f'{args.path}: table of contents is current')
        return 0
    if result.changed:
        try:
            args.path.write_text(result.updated, encoding='utf-8')
        except OSError as exc:
            print(f'mdtoc: {exc}', file=sys.stderr)
            return 2
        if not args.quiet:
            print(f'{args.path}: updated {len(result.headings)} headings')
    elif not args.quiet:
        print(f'{args.path}: no changes')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
