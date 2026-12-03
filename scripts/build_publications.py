#!/usr/bin/env python3
"""Generate the existing Academic Pages JSON schema and downloadable BibTeX."""
import argparse
import calendar
import html
import json
from pathlib import Path
import re
import sys

import bibtexparser
from bibtexparser.bparser import BibTexParser
from bibtexparser.bwriter import BibTexWriter
from bibtexparser.customization import splitname
from pylatexenc.latex2text import LatexNodes2Text

ROOT = Path(__file__).resolve().parents[1]
LATEX = LatexNodes2Text()
SELF_NAMES = {'Daigo Fujii', 'D. Fujii', '藤井 大悟'}
MONTHS = {name.lower(): calendar.month_name[i] for i, name in enumerate(calendar.month_abbr) if name}


def plain(value):
    return ' '.join(LATEX.latex_to_text(value).split())


def authors(value):
    result = []
    for raw in re.split(r'\s+and\s+', value):
        raw = raw.strip()
        if not raw:
            continue
        if re.search(r'[\u3040-\u9fff]', raw):
            # Japanese sources use family, given; do not apply Western reversal.
            name = plain(raw).replace(', ', ' ').replace(',', ' ')
        else:
            parts = splitname(raw)
            name = plain(' '.join(parts['first'] + parts['von'] + parts['last']))
            if parts['jr']:
                name += ', ' + plain(' '.join(parts['jr']))
        escaped = html.escape(name)
        result.append(f'**{escaped}**' if name in SELF_NAMES else escaped)
    if len(result) < 2:
        return ''.join(result)
    if len(result) == 2:
        return ' and '.join(result)
    return ', '.join(result[:-1]) + ', and ' + result[-1]


def render(source, groups):
    parser = BibTexParser(common_strings=True)
    database = bibtexparser.loads(source, parser=parser)
    # The parser otherwise silently ignores malformed records.
    expected = len(re.findall(r'(?mi)^\s*@(?!(?:comment|string|preamble)\b)\w+\s*[{(]', source))
    if len(database.entries) != expected:
        raise ValueError('Some BibTeX records could not be parsed')
    if not database.entries:
        raise ValueError('No BibTeX records found')
    output = [dict(group, entries=[]) for group in groups]
    lookup = {group['heading']: group['entries'] for group in output}
    files = {}
    for record in database.entries:
        key = record['ID']
        if not re.fullmatch(r'[A-Za-z0-9_-]+', key) or f'{key}.bib' in files:
            raise ValueError(f'Invalid or duplicate citation key: {key}')
        group = record.get('site_group')
        if group not in lookup:
            raise ValueError(f'{key}: unknown or missing site_group: {group}')
        title = plain(record.get('title', ''))
        venue = plain(record.get('site_venue') or record.get('journal') or record.get('booktitle', ''))
        if not title or not venue:
            raise ValueError(f'{key}: title and venue are required')
        month_value = record.get('month', '').lower()
        month_number = next((i for i in range(1, 13) if month_value in (calendar.month_abbr[i].lower(), calendar.month_name[i].lower(), str(i), f'{i:02d}')), 0)
        sort_date = record.get('site_event_date', f"{record.get('year', '0000')}-{month_number:02d}")
        entry = {'title': title, 'venue': venue, 'sort_date': sort_date}
        for field in ['venue_abbr', 'venue_context', 'venue_year', 'venue_event', 'presentation']:
            if record.get('site_' + field):
                entry[field] = plain(record['site_' + field])
        if record.get('author'):
            entry['authors'] = authors(record['author'])
        # Keep descriptive metadata in a consistent order in both languages.
        event_month = int(sort_date[5:7]) if re.fullmatch(r'\d{4}-\d{2}', sort_date) else month_number
        year = record.get('site_event_date', record.get('year', ''))[:4]
        date_en = f'{calendar.month_name[event_month]} {year}' if event_month else year
        date_ja = f'{year}年{event_month}月' if event_month else f'{year}年' if year else ''
        details_en, details_ja = [date_en], [date_ja]
        if record.get('site_location'):
            location = plain(record['site_location'])
            details_en.append(location)
            details_ja.append(location)
        if record.get('journal') and record.get('volume'):
            volume = record['volume']
            number = record.get('number')
            details_en.append(f'Vol. {volume}' + (f', No. {number}' if number else ''))
            details_ja.append(f'{volume}巻' + (f'{number}号' if number else ''))
        if record.get('journal') and record.get('pages'):
            pages = record['pages'].replace('--', '–')
            pages = re.sub(r'(?<=\d)-(?=\d)', '–', pages)
            details_en.append(f'pp. {pages}')
            details_ja.append(f'pp. {pages}')
        entry['details'] = ' · '.join(filter(None, details_en))
        entry['details_ja'] = ' · '.join(filter(None, details_ja))
        for field, target in [('site_award', 'award'), ('note', 'note'), ('pdf', 'pdf'), ('doi', 'doi'), ('github', 'github')]:
            if record.get(field):
                entry[target] = plain(record[field]) if field in ['site_award', 'note'] else record[field]
        links = []
        if record.get('slides'):
            links.append({'label': 'Slides', 'url': record['slides']})
        if record.get('poster'):
            links.append({'label': 'Poster', 'url': record['poster']})
        if links:
            entry['links'] = links
        lookup[group].append(entry)
        citation = {k: v for k, v in record.items() if not k.startswith('site_') and k not in ['pdf', 'github', 'slides', 'poster']}
        if record.get('site_source_kind') == 'user-provided-pending':
            citation.setdefault('note', 'Provisional user-provided record; public bibliographic metadata not independently verified')
        db = bibtexparser.bibdatabase.BibDatabase()
        db.entries = [citation]
        writer = BibTexWriter()
        files[f'{key}.bib'] = bibtexparser.dumps(db, writer)
    return json.dumps(output, ensure_ascii=False, indent=2) + '\n', files


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='Fail if generated files are stale; do not write')
    args = cli.parse_args()
    try:
        generated, citations = render((ROOT / '_bibliography/publications.bib').read_text(), json.loads((ROOT / '_bibliography/groups.json').read_text()))
        targets = {ROOT / '_data/publications.json': generated}
        targets.update({ROOT / 'files/bibtex' / name: text for name, text in citations.items()})
        stale = [str(path.relative_to(ROOT)) for path, text in targets.items() if not path.exists() or path.read_text() != text]
        obsolete = set((ROOT / 'files/bibtex').glob('*.bib')) - set(targets)
        if args.check:
            if stale or obsolete:
                raise ValueError('Run scripts/build_publications.py; stale files: ' + ', '.join(stale + [str(p) for p in obsolete]))
        else:
            for path, text in targets.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                if not path.exists() or path.read_text() != text:
                    path.write_text(text)
            for path in obsolete:
                path.unlink()
        print(f'{len(citations)} bibliography records {"checked" if args.check else "generated"}')
    except (ValueError, KeyError) as error:
        print(f'Bibliography error: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
