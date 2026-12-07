import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import generate_api_sbom


class ApiSbomTests(unittest.TestCase):
    def test_lock_parser_normalizes_sorts_and_requires_exact_pins(self):
        with tempfile.TemporaryDirectory() as folder:
            lock = Path(folder) / 'requirements-lock.txt'
            lock.write_text('# pinned packages\nZed_pkg==1.2\nalpha==2.0\n', encoding='utf-8')
            raw, packages = generate_api_sbom.load_lock(lock)
            self.assertEqual(raw, lock.read_bytes())
            self.assertEqual(packages, [('alpha', '2.0'), ('zed-pkg', '1.2')])

    def test_lock_parser_rejects_unpinned_duplicate_empty_and_malformed_entries(self):
        cases = [
            b'package>=1.0\n',
            b'Foo_Bar==1.0\nfoo-bar==2.0\n',
            b'# only a comment\n\n',
            b'bad name==1.0\n',
        ]
        with tempfile.TemporaryDirectory() as folder:
            lock = Path(folder) / 'requirements-lock.txt'
            for raw in cases:
                lock.write_bytes(raw)
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    generate_api_sbom.load_lock(lock)

    def test_document_binds_lock_hash_packages_and_relationships(self):
        raw = b'alpha==2.0\nzeta==1.1\n'
        packages = [('alpha', '2.0'), ('zeta', '1.1')]
        document = generate_api_sbom.make_document(raw, packages)
        expected_hash = hashlib.sha256(raw).hexdigest()
        self.assertEqual(document['spdxVersion'], 'SPDX-2.3')
        self.assertIn(expected_hash, document['packages'][0]['versionInfo'])
        self.assertIn(expected_hash, document['annotations'][0]['comment'])
        self.assertEqual(
            [item['name'] for item in document['packages'][1:]],
            ['alpha', 'zeta'],
        )
        self.assertEqual(len(document['relationships']), 3)
        self.assertTrue(all(item['relationshipType'] == 'CONTAINS'
                            for item in document['relationships'][1:]))
        self.assertEqual(
            len({item['SPDXID'] for item in document['packages']}),
            len(document['packages']),
        )
        self.assertTrue(all(item['licenseDeclared'] == 'NOASSERTION'
                            for item in document['packages']))

    def test_cli_writes_parseable_spdx_for_the_exact_lock_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            output = base / 'inventory.spdx.json'
            raw = b'alpha==2.0\n'
            packages = [('alpha', '2.0')]
            with patch.object(generate_api_sbom, 'load_lock', return_value=(raw, packages)), patch(
                'sys.argv', ['generate_api_sbom.py', '--output', str(output)]
            ):
                self.assertEqual(generate_api_sbom.main(), 0)
            document = json.loads(output.read_text(encoding='utf-8'))
            self.assertEqual(document['spdxVersion'], 'SPDX-2.3')
            self.assertIn(hashlib.sha256(raw).hexdigest(),
                          document['annotations'][0]['comment'])

    def test_cli_refuses_bad_lock_without_creating_an_inventory(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'inventory.spdx.json'
            with patch.object(generate_api_sbom, 'load_lock',
                              side_effect=ValueError('invalid pin')), patch(
                'sys.argv', ['generate_api_sbom.py', '--output', str(output)]
            ):
                self.assertEqual(generate_api_sbom.main(), 2)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
