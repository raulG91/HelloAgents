import unittest

from split_bill.core import (
    format_euros,
    parse_amount,
    parse_person,
    split,
    split_weighted,
)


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


class ParsePersonTest(unittest.TestCase):
    def test_name_without_weight_has_weight_one(self):
        self.assertEqual(parse_person("Ana"), ("Ana", 1))

    def test_name_with_weight(self):
        self.assertEqual(parse_person("Luis:2"), ("Luis", 2))

    def test_name_with_colon_keeps_everything_before_last_colon(self):
        self.assertEqual(parse_person("a:b:3"), ("a:b", 3))

    def test_invalid_weights_are_rejected_with_clear_message(self):
        for text in ["Luis:0", "Luis:-1", "Luis:1.5", "Luis:1,5", "Luis:abc",
                     "Luis:", "Luis:+2", "Luis: 2"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as context:
                    parse_person(text)
                self.assertIn("Peso no válido", str(context.exception))

    def test_empty_name_is_rejected(self):
        with self.assertRaises(ValueError) as context:
            parse_person(":2")
        self.assertIn("Falta el nombre", str(context.exception))

    def test_blank_or_missing_name_is_rejected_with_clear_message(self):
        for text in ["", "   ", ":2", " :2", "   :2", "  :1"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as context:
                    parse_person(text)
                self.assertIn("Falta el nombre", str(context.exception))

    def test_spaces_around_name_are_trimmed(self):
        self.assertEqual(parse_person("  Ana  "), ("Ana", 1))
        self.assertEqual(parse_person(" Luis :2"), ("Luis", 2))


class SplitWeightedTest(unittest.TestCase):
    def test_weights_one_two_one_on_60_euros(self):
        self.assertEqual(split_weighted(6000, [("Ana", 1), ("Luis", 2), ("Marta", 1)]),
                         {"Ana": 1500, "Luis": 3000, "Marta": 1500})

    def test_three_people_equal_weights_add_up_to_total(self):
        result = split_weighted(1000, [("Ana", 1), ("Luis", 1), ("Marta", 1)])
        self.assertEqual(sum(result.values()), 1000)

    def test_uneven_remainders_by_hand(self):
        # 1000 / 7 weight units: floors are 142, 142, 142, 571 (sum 997).
        # Remainders are 6, 6, 6, 3, so the 3 leftover cents go to the first three.
        people = [("Ana", 1), ("Luis", 1), ("Marta", 1), ("Pedro", 4)]
        self.assertEqual(split_weighted(1000, people),
                         {"Ana": 143, "Luis": 143, "Marta": 143, "Pedro": 571})

    def test_single_person_gets_whole_total(self):
        self.assertEqual(split_weighted(1234, [("Ana", 3)]), {"Ana": 1234})

    def test_single_person_split_gets_whole_total(self):
        self.assertEqual(split(1234, ["Ana"]), {"Ana": 1234})

    def test_zero_total(self):
        self.assertEqual(split_weighted(0, [("Ana", 1), ("Luis", 2), ("Marta", 1)]),
                         {"Ana": 0, "Luis": 0, "Marta": 0})

    def test_one_cent_among_several_people_goes_to_first_person(self):
        self.assertEqual(split_weighted(1, [("Ana", 1), ("Luis", 1), ("Marta", 1)]),
                         {"Ana": 1, "Luis": 0, "Marta": 0})

    def test_one_cent_goes_to_heaviest_remainder(self):
        self.assertEqual(split_weighted(1, [("Ana", 1), ("Luis", 2)]),
                         {"Ana": 0, "Luis": 1})

    def test_shares_always_add_up_exactly(self):
        totals = [0, 1, 2, 7, 99, 100, 999, 1000, 1001, 6000, 12345]
        weight_sets = [
            [1],
            [1, 1],
            [1, 1, 1],
            [1, 2, 1],
            [3, 3, 3, 3, 3],
            [1, 1, 1, 4],
            [7, 11, 13],
            [1, 100, 1000],
        ]
        for total in totals:
            for weights in weight_sets:
                people = [(f"P{index}", weight) for index, weight in enumerate(weights)]
                with self.subTest(total=total, weights=weights):
                    result = split_weighted(total, people)
                    self.assertEqual(sum(result.values()), total)
                    self.assertTrue(all(cents >= 0 for cents in result.values()))

    def test_output_keeps_input_order(self):
        result = split_weighted(1000, [("Marta", 1), ("Ana", 4), ("Luis", 1)])
        self.assertEqual(list(result), ["Marta", "Ana", "Luis"])

    def test_no_people(self):
        self.assertRaises(ValueError, split_weighted, 1000, [])

    def test_repeated_name_is_rejected_with_clear_message(self):
        with self.assertRaises(ValueError) as context:
            split_weighted(1000, [("Ana", 1), ("Ana", 2)])
        self.assertIn("Nombre repetido", str(context.exception))

    def test_names_differing_only_in_case_are_accepted(self):
        self.assertEqual(split_weighted(1000, [("Ana", 1), ("ana", 1)]),
                         {"Ana": 500, "ana": 500})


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

    def test_repeated_name_is_rejected_with_clear_message(self):
        with self.assertRaises(ValueError) as context:
            split(1000, ["Ana", "Ana"])
        self.assertIn("Nombre repetido", str(context.exception))

    def test_names_differing_only_in_case_are_accepted(self):
        self.assertEqual(split(1000, ["Ana", "ana"]), {"Ana": 500, "ana": 500})


class FormatEurosTest(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_euros(1250), "12,50 €")

    def test_small_amount(self):
        self.assertEqual(format_euros(5), "0,05 €")


if __name__ == "__main__":
    unittest.main()
