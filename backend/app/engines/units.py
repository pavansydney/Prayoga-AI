"""Deterministic unit conversion within a single physical dimension."""

# unit -> (dimension, size in the dimension's base unit)
UNITS = {
    "ml": ("volume", 1.0),
    "L": ("volume", 1000.0),
    "cm": ("length", 0.01),
    "m": ("length", 1.0),
    "km": ("length", 1000.0),
    "g": ("mass", 1.0),
    "kg": ("mass", 1000.0),
    "s": ("time", 1.0),
    "min": ("time", 60.0),
    "h": ("time", 3600.0),
    "Wh": ("energy", 1.0),
    "kWh": ("energy", 1000.0),
}


def convert(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit == to_unit:
        return value
    if from_unit not in UNITS or to_unit not in UNITS:
        raise ValueError(f"Cannot convert {from_unit} to {to_unit}")
    (from_dim, from_size), (to_dim, to_size) = UNITS[from_unit], UNITS[to_unit]
    if from_dim != to_dim:
        raise ValueError(f"Cannot convert {from_dim} to {to_dim}")
    return value * from_size / to_size
