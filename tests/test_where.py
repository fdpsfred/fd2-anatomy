"""Test of where.py: a source file of src/ gets its test file, anything else is refused."""
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def where(*args):
    return subprocess.run([sys.executable, str(HERE / 'where.py'), *args],
                          capture_output=True, text=True, encoding='utf-8')


class WhereTest(unittest.TestCase):
    def test_every_source_file_has_an_answer(self):
        for path in sorted((HERE.parent / 'src').rglob('*.c')):
            name = path.relative_to(HERE.parent / 'src').as_posix()
            with self.subTest(name):
                run = where(name)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertIn('test leaf  : tests/', run.stdout)

    def test_a_name_that_is_no_source_file_is_refused(self):
        for name in ('fd2_delay_400ms', 'battle/no_such.c', '--help'):
            with self.subTest(name):
                run = where(name)
                self.assertNotEqual(run.returncode, 0)
                self.assertNotIn('test leaf', run.stdout)


if __name__ == '__main__':
    unittest.main()
