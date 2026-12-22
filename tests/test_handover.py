"""Check both the development repository and an extracted runtime handover."""
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src import ROOT, RESULTS, app
from src.analysis_energy import read
from src.evaluate import source_fingerprints


class Handover(unittest.TestCase):
    def test_standalone_replay(self):
        # Build the offline page without writing to the copy supplied to the reviewer.
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / 'demo' / 'Demo.html'
            with patch.object(app, 'dest', target):
                app.build()
            self.assertEqual(app.dest, ROOT / 'demo' / 'Demo.html')
            self.assertEqual(target.read_bytes(), app.dest.read_bytes())
            self.assertNotIn('/*STATE*/', target.read_text(encoding='utf8'))

    def test_rerun_sources(self):
        inputs = source_fingerprints()
        self.assertEqual(set(inputs), {
            'src/analysis_energy.py', 'src/evaluate.py', 'src/agent.py',
            'results/sample.json', 'results/metrics.json',
        })
        for name, digest in inputs.items():
            self.assertEqual(digest, sha256((ROOT / name).read_bytes()).hexdigest())
        archive = read('replication.json')['metadata']['source_sha256']
        for name in ('results/sample.json', 'results/metrics.json'):
            self.assertEqual(inputs[name], archive[name])

    def test_reading_paths(self):
        # ZIP links to the five files one level up, while Git links into deliverables/.
        for source in [ROOT/'README.md', ROOT/'DESIGN.md', RESULTS/'REPORT.md']:
            links = re.findall(r'\]\(([^)]+)\)', source.read_text(encoding='utf8'))
            self.assertTrue(links, source.name)
            for link in links:
                if not link.startswith(('https:', 'http:', '#', 'mailto:')):
                    self.assertTrue((source.parent / link.split('#')[0]).exists(), (source, link))

    def test_bundled_data(self):
        from src.download import sources, matches

        self.assertTrue(matches(RESULTS/'LICENSE', sources['LICENSE']))
        sample = read('sample.json')
        self.assertEqual(sample['sha256'], {k: v for k, v in sources.items() if k != 'LICENSE'})
        self.assertEqual(len(sample['time']), len(sample['y']))
