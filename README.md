# Optical Network Toolkit

A lightweight, open-source Python toolkit for first-pass optical network planning and education.

## Why this project?

Optical network engineering can require specialized commercial software. This project aims to make basic optical power budgets and frequency-grid calculations accessible to students, engineers, and independent developers without proprietary dependencies. It is an early-stage project and does not yet claim adoption or download figures.

## Features

- Estimate optical span loss, received power, and power margin.
- Model connector and splice losses and amplifier gain.
- Generate configurable DWDM frequency grids and corresponding vacuum wavelengths.
- Export results as machine-readable JSON.
- Run automated tests without external packages.

## Quick start

Requires Python 3.10 or newer. No third-party dependencies.

```bash
python optical_toolkit.py budget --tx-dbm 0 --distance-km 80 --attenuation-db-km 0.2 --connector-loss-db 1 --splice-loss-db 1 --rx-sensitivity-dbm -25 --reserve-db 3
```

Example result:

```json
{
  "passive_loss_db": 18.0,
  "predicted_rx_dbm": -18.0,
  "remaining_margin_db": 4.0,
  "meets_target": true
}
```

Generate a sample 50 GHz frequency grid:

```bash
python optical_toolkit.py grid --start-thz 191.3 --stop-thz 191.5 --spacing-ghz 50
```

## Model and limitations

- Passive loss = distance × attenuation + connector loss + splice loss.
- Received power = transmitter power − passive loss + amplifier gain.
- Remaining margin = received power − receiver sensitivity − engineering reserve.
- Vacuum wavelength (nm) = 299792.458 / frequency (THz).

These are simplified estimates, not equipment-specific design or certification tools. The calculations do not model OSNR, nonlinear effects, dispersion, amplifier saturation, receiver overload, or filter passbands. Actual deployments require validated equipment data and measurements. The grid is user-defined, not a guarantee of compliance with an optical standard.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- Multi-span optical link modeling.
- CSV input and output for engineering workflows.
- Visual link-budget reports.
- Educational examples and Spanish documentation.

## Contributing

Issues, reproducible bug reports, and pull requests are welcome. Add tests for changes to engineering calculations.

## License

MIT.
