"""Core logic: parse amounts, split a total and format euros. Money is always int cents."""


def parse_amount(text):
    """Convert "12,50", "12.5" or "60" into cents (int)."""
    cleaned = text.strip().replace(",", ".")
    if cleaned.count(".") > 1:
        raise ValueError(f"Importe no válido: {text!r}")
    whole, separator, fraction = cleaned.partition(".")
    if not whole.isdigit() or (separator and not fraction.isdigit()) or len(fraction) > 2:
        raise ValueError(f"Importe no válido: {text!r}")
    return int(whole) * 100 + int(fraction.ljust(2, "0") or "0")


def parse_person(text):
    """Parse "Name" or "Name:weight" into (name, weight_int); no weight means 1."""
    if ":" not in text:
        name = text.strip()
        if not name:
            raise ValueError(f"Falta el nombre en {text!r}.")
        return (name, 1)
    name, _, weight = text.rpartition(":")
    name = name.strip()
    if not name:
        raise ValueError(f"Falta el nombre en {text!r}.")
    if not (weight.isascii() and weight.isdigit() and int(weight) > 0):
        raise ValueError(
            f"Peso no válido para {name}: {weight!r}. "
            "Tiene que ser un número entero mayor que 0."
        )
    return (name, int(weight))


def split_weighted(total, people):
    """Return {name: cents} for (name, weight) pairs, keeping input order.

    Largest remainder method with integer math; ties go to the earliest person.
    """
    if not people:
        raise ValueError("Hace falta al menos una persona.")
    seen = set()
    for name, _ in people:
        if name in seen:
            raise ValueError(
                f"Nombre repetido: {name}. Cada persona tiene que tener un nombre distinto."
            )
        seen.add(name)
    weight_sum = sum(weight for _, weight in people)
    shares = [total * weight // weight_sum for _, weight in people]
    remainders = [total * weight % weight_sum for _, weight in people]
    leftover = total - sum(shares)
    order = sorted(range(len(people)), key=lambda index: (-remainders[index], index))
    for index in order[:leftover]:
        shares[index] += 1
    return {name: shares[index] for index, (name, _) in enumerate(people)}


def split(total, people):
    """Return {person: cents} splitting total equally; shares add up exactly."""
    return split_weighted(total, [(person, 1) for person in people])


def format_euros(cents):
    """Format cents as "12,50 €"."""
    return f"{cents // 100},{cents % 100:02d} €"
