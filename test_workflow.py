from pathlib import Path
from tempfile import TemporaryDirectory
import contextlib
import io
import json
import unittest

import workflow


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.data = workflow.read_catalog(workflow.ROOT / 'catalog.json')

    def test_selection_order_and_separation(self):
        selected = workflow.choose(self.data, ['flipper', 'pathspark', 'terpcop'])
        self.assertEqual(['flipper', 'terpcop'], [r['id'] for r in selected['projects']])
        self.assertEqual(['pathspark'], [r['id'] for r in selected['experience']])
        self.assertNotIn('Leg-spin', workflow.render(selected))

    def test_unknown_and_duplicate_ids_fail(self):
        for ids in ([], ['unknown'], ['terpcop', 'terpcop']):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                workflow.choose(self.data, ids)

    def test_render_escapes_input(self):
        self.data['name'] = '<script>alert(1)</script>'
        page = workflow.render(self.data)
        self.assertNotIn('<script>', page)
        self.assertIn('&lt;script&gt;', page)

    def test_no_unsafe_or_credentialed_urls(self):
        for url in ('javascript:alert(1)', 'https://user:password@example.com'):
            with TemporaryDirectory() as folder, self.subTest(url=url):
                path = Path(folder) / 'catalog.json'
                self.data['projects'][0]['url'] = url
                path.write_text(json.dumps(self.data))
                with self.assertRaises(ValueError):
                    workflow.read_catalog(path)

    def test_command_line_and_no_overwrite(self):
        with TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            out = Path(folder) / 'output' / 'resume.html'
            args = ['build', '--select', 'flipper', '--output', str(out)]
            self.assertEqual(0, workflow.main(args))
            before = out.read_bytes()
            self.assertEqual(2, workflow.main(args))
            self.assertEqual(before, out.read_bytes())

    def test_tag_filter(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(0, workflow.main(['list', '--tag', 'React']))
        self.assertIn('terpcop', out.getvalue())
        self.assertNotIn('battlebot', out.getvalue())


if __name__ == '__main__':
    unittest.main()
