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
    """Return {person: cents}; each person pays total // number of people."""
    if not people:
        raise ValueError("Hace falta al menos una persona.")
    share = total // len(people)
    return {person: share for person in people}


def format_euros(cents):
    """Format cents as "12,50 €"."""
    return f"{cents // 100},{cents % 100:02d} €"
