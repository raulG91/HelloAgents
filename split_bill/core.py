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


def split(total, people):
    """Return {person: cents}; the shares add up exactly to total.

    Each person pays total // number of people, and the leftover cents go
    one each to the first people in the list.
    """
    if not people:
        raise ValueError("Hace falta al menos una persona.")
    share, leftover = divmod(total, len(people))
    return {person: share + (1 if index < leftover else 0)
            for index, person in enumerate(people)}


def format_euros(cents):
    """Format cents as "12,50 €"."""
    return f"{cents // 100},{cents % 100:02d} €"
