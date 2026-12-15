import unittest

from split_bill.core import format_euros, parse_amount, split


class ParseAmountTest(unittest.TestCase):
    def test_comma_decimal(self):
        self.assertEqual(parse_amount("12,50"), 1250)

    def test_dot_decimal_one_digit(self):
        self.assertEqual(parse_amount("12.5"), 1250)

    def test_whole_number(self):
        self.assertEqual(parse_amount("60"), 6000)

    def test_returns_int(self):
        self.assertIsInstance(parse_amount("0,99"), int)

    def test_invalid_inputs(self):
        for text in ["", "abc", "1,2,3", "12,345", "-5", ",5", "12,"]:
            with self.subTest(text=text):
                self.assertRaises(ValueError, parse_amount, text)


class SplitTest(unittest.TestCase):
    def test_even_split(self):
        self.assertEqual(split(6000, ["Ana", "Luis", "Marta"]),
                         {"Ana": 2000, "Luis": 2000, "Marta": 2000})

    def test_uneven_split_gives_leftover_cents_to_first_people(self):
        self.assertEqual(split(1000, ["Ana", "Luis", "Marta"]),
                         {"Ana": 334, "Luis": 333, "Marta": 333})
        self.assertEqual(split(1100, ["Ana", "Luis", "Marta"]),
                         {"Ana": 367, "Luis": 367, "Marta": 366})

    def test_uneven_split_amounts_add_up_to_total(self):
        people = ["Ana", "Luis", "Marta"]
        result = split(1000, people)
        self.assertEqual(sum(result.values()), 1000)
        self.assertEqual(set(result), set(people))

    def test_no_people(self):
        self.assertRaises(ValueError, split, 1000, [])


class FormatEurosTest(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_euros(1250), "12,50 €")

    def test_small_amount(self):
        self.assertEqual(format_euros(5), "0,05 €")


if __name__ == "__main__":
    unittest.main()
