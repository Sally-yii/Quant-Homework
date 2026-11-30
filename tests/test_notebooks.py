"""交付的 Notebook 必须有真实执行输出和内嵌图像，便于 GitHub 直接查看。"""

import unittest
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]


class NotebookOutputTests(unittest.TestCase):
    def test_executed_notebooks_embed_challenge_figures(self):
        for chapter, minimum in [('chapter01', 1), ('chapter02', 2)]:
            with self.subTest(chapter=chapter):
                nb = nbformat.read(ROOT / chapter / 'solution.ipynb', as_version=4)
                images = 0
                for cell in nb.cells:
                    if cell.cell_type != 'code':
                        continue
                    self.assertIsNotNone(cell.execution_count)
                    for output in cell.get('outputs', []):
                        self.assertNotEqual(output.output_type, 'error')
                        images += int('image/png' in output.get('data', {}))
                self.assertGreaterEqual(images, minimum, '图表必须内嵌到 Notebook 输出')


if __name__ == '__main__':
    unittest.main()
