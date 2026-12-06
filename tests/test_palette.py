from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from palette import HEX, Library, contrasting_text, export_png, generate_palette


class PaletteTests(unittest.TestCase):
    def test_generation(self):
        for _ in range(100):
            colors = generate_palette()
            self.assertEqual(len(set(colors)), 5)
            self.assertTrue(all(HEX.fullmatch(c) for c in colors))
        self.assertEqual(contrasting_text('#000000'), '#FFFFFF')
        self.assertEqual(contrasting_text('#FFFFFF'), '#111111')

    def test_persistence_and_recovery(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'palettes.json'
            library = Library(path)
            self.assertEqual(library.records, [])
            path.write_bytes(b'{broken')
            library = Library(path)
            self.assertTrue(library.warning)
            colors = generate_palette()
            library.add('Study', colors)
            self.assertEqual(next(path.parent.glob('palettes-recovery-*.json')).read_bytes(), b'{broken')
            self.assertEqual(Library(path).records, [{'name': 'Study', 'colors': colors}])
            library.delete(0)
            self.assertEqual(Library(path).records, [])

    def test_png(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'study.png'
            export_png(['#112233'] * 5, path)
            with Image.open(path) as image:
                self.assertEqual(image.format, 'PNG')
                self.assertEqual(image.size, (1500, 660))
                self.assertEqual(image.getpixel((50, 150)), (17, 34, 51))
