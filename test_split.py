from image_split import split_images
from PIL import Image
from pathlib import Path
import tempfile
import unittest


class ImageTests(unittest.TestCase):
    def test_split(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for i in range(20):
                d = root / str(i//10)
                d.mkdir(exist_ok=True)
                Image.new('RGB',(6,6),(i,0,0)).save(d/f'{i}.png')
            (d/'copy.png').write_bytes((d/'19.png').read_bytes())
            parts, names = split_images(root)
            self.assertEqual(split_images(root),(parts,names))
            self.assertEqual([len(x) for x in parts.values()],[14,4,2])
            self.assertEqual(len({p for rows in parts.values() for p,_ in rows}),20)
            (d/'other.png').write_bytes((root/'0/0.png').read_bytes())
            with self.assertRaises(ValueError):
                split_images(root)
