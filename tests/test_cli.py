import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from split_bill.cli import main


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class MainTest(unittest.TestCase):
    def test_example(self):
        code, out, _ = run(["60", "Ana", "Luis", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "Ana: 20,00 €\nLuis: 20,00 €\nMarta: 20,00 €\n")

    def test_example_with_weight(self):
        code, out, err = run(["60", "Ana", "Luis:2", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out, "Ana: 15,00 €\nLuis: 30,00 €\nMarta: 15,00 €\n")

    def test_missing_people(self):
        code, out, err = run(["60"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Uso:", err)

    def test_invalid_amount(self):
        code, _, err = run(["abc", "Ana"])
        self.assertEqual(code, 2)
        self.assertIn("Importe no válido", err)

    def test_zero_weight_is_rejected(self):
        code, out, err = run(["60", "Ana", "Luis:0"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Peso no válido", err)

    def test_non_numeric_weight_is_rejected(self):
        code, out, err = run(["60", "Ana", "Luis:abc"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Peso no válido", err)

    def test_decimal_weight_is_rejected(self):
        code, out, err = run(["60", "Ana", "Luis:1.5"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Peso no válido", err)

    def test_ten_euros_among_three_people_splits_uneven_cents(self):
        code, out, err = run(["10", "Ana", "Luis", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out, "Ana: 3,34 €\nLuis: 3,33 €\nMarta: 3,33 €\n")

    def test_repeated_name_is_rejected(self):
        code, out, err = run(["10", "Ana", "Ana"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Nombre repetido", err)

    def test_empty_name_is_rejected(self):
        code, out, err = run(["60", "", "Ana"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Falta el nombre", err)


if __name__ == "__main__":
    unittest.main()
