import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_publications import authors, render, ROOT

GROUPS = [{'heading': 'Papers', 'heading_ja': '論文'}]
RECORD = r'''@inproceedings{paper,
 title = {{WebAssembly} and G\"{o}del},
 author = {Fujii, Daigo and Matsubara, Katsuya},
 booktitle = {Example Conference}, year = {2025}, month = mar,
 site_group = {Papers}, site_venue_abbr = {EX},
 site_venue_context = {co-located with Example}, site_venue_year = {2025}, doi = {10.1234/example},
 slides = {https://example.org/slides}
}'''


class BibliographyTests(unittest.TestCase):
    def test_standard_bibtex_and_latex(self):
        data, files = render(RECORD, GROUPS)
        entry = json.loads(data)[0]['entries'][0]
        self.assertEqual(entry['title'], 'WebAssembly and Gödel')
        self.assertEqual(entry['authors'], '**Daigo Fujii** and Katsuya Matsubara')
        self.assertEqual(entry['doi'], '10.1234/example')
        self.assertEqual(entry['venue_abbr'], 'EX')
        self.assertEqual(entry['venue_context'], 'co-located with Example')
        self.assertEqual(entry['venue_year'], '2025')
        self.assertIn('March', entry['details'])
        self.assertEqual([link['label'] for link in entry['links']], ['Slides'])
        self.assertNotIn('site_group', files['paper.bib'])
        self.assertIn('Example Conference', files['paper.bib'])

    def test_japanese_author_order(self):
        self.assertEqual(authors('藤井, 大悟 and 松原, 克弥'), '**藤井 大悟** and 松原 克弥')
        self.assertEqual(authors('藤井 大悟'), '**藤井 大悟**')
        self.assertEqual(authors('Fujii, D.'), '**D. Fujii**')

    def test_duplicate_keys_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            render(RECORD + '\n' + RECORD, GROUPS)

    def test_unknown_group_rejected(self):
        with self.assertRaisesRegex(ValueError, 'site_group'):
            render(RECORD.replace('{Papers}', '{Other}'), GROUPS)

    def test_unparsed_record_rejected(self):
        with self.assertRaises(ValueError):
            render(RECORD + '\n@article{unfinished, title = {open', GROUPS)

    def test_existing_bibliography_complete(self):
        text, files = render((ROOT / '_bibliography/publications.bib').read_text(), json.loads((ROOT / '_bibliography/groups.json').read_text()))
        data = json.loads(text)
        entries = [entry for group in data for entry in group['entries']]
        self.assertEqual(len(entries), 13)
        self.assertEqual(len(files), 13)
        self.assertTrue(all('**' in entry['authors'] for entry in entries if 'authors' in entry))
        self.assertEqual(sum(bool(entry.get('doi')) for entry in entries), 3)
        self.assertEqual(sum(bool(entry.get('pdf')) for entry in entries), 5)


if __name__ == '__main__':
    unittest.main()
