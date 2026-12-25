"""Dependency-free planning utilities for optical links."""
import argparse
from dataclasses import dataclass, asdict
from decimal import Decimal
import json
import math


def finite(value):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("Values must be finite.")
    return value


def nonnegative(value):
    value = finite(value)
    if value < 0:
        raise ValueError("Losses and distances must be nonnegative.")
    return value


@dataclass(frozen=True)
class LinkBudget:
    passive_loss_db: float
    predicted_rx_dbm: float
    remaining_margin_db: float
    meets_target: bool


def link_budget(tx_dbm, distance_km, attenuation_db_km, connector_loss_db=0,
                splice_loss_db=0, amplifier_gain_db=0, rx_sensitivity_dbm=-20,
                reserve_db=0):
    """Calculate a first-order power budget, excluding noise and saturation."""
    tx, sensitivity, gain = map(finite, (tx_dbm, rx_sensitivity_dbm, amplifier_gain_db))
    distance, attenuation, connectors, splices, reserve = map(
        nonnegative, (distance_km, attenuation_db_km, connector_loss_db,
                      splice_loss_db, reserve_db)
    )
    loss = distance * attenuation + connectors + splices
    received = tx - loss + gain
    margin = received - sensitivity - reserve
    return LinkBudget(loss, received, margin, margin >= 0)


def frequency_grid(start_thz, stop_thz, spacing_ghz):
    """Return frequencies in THz, including endpoints when aligned."""
    start, stop, step = (Decimal(str(v)) for v in (start_thz, stop_thz, spacing_ghz))
    if not all(v.is_finite() for v in (start, stop, step)):
        raise ValueError("Frequencies and spacing must be finite.")
    step /= 1000
    if start <= 0 or stop < start or step <= 0:
        raise ValueError("Use a positive start and spacing, with stop >= start.")
    count = int((stop - start) // step) + 1
    if count > 100_000:
        raise ValueError("Grid exceeds 100,000 frequencies.")
    return [float(start + step * i) for i in range(count)]


def wavelength_nm(frequency_thz):
    """Convert positive optical frequency to vacuum wavelength."""
    frequency = finite(frequency_thz)
    if frequency <= 0:
        raise ValueError("Frequency must be positive.")
    return 299792.458 / frequency


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    budget = sub.add_parser("budget", help="Calculate optical link power budget.")
    for flag in ("tx-dbm", "distance-km", "attenuation-db-km", "rx-sensitivity-dbm"):
        budget.add_argument("--" + flag, type=float, required=True)
    for flag in ("connector-loss-db", "splice-loss-db", "amplifier-gain-db", "reserve-db"):
        budget.add_argument("--" + flag, type=float, default=0)
    grid = sub.add_parser("grid", help="List optical carrier frequencies.")
    for flag in ("start-thz", "stop-thz", "spacing-ghz"):
        grid.add_argument("--" + flag, required=True)
    args = vars(parser.parse_args())
    command = args.pop("command")
    try:
        if command == "budget":
            result = asdict(link_budget(**args))
        else:
            frequencies = frequency_grid(**args)
            result = {"channel_count": len(frequencies), "channels": [
                {"frequency_thz": f, "wavelength_nm": round(wavelength_nm(f), 4)}
                for f in frequencies
            ]}
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, ArithmeticError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
