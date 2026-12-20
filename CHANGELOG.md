# Changelog

## 1.0.0 — first public-release candidate

- New translated calculated filter-status sensor with fixed warning thresholds based on the Mixxo manual: below 10% or below 14 forecast days; exact zero reported remaining volume takes priority.
- Unknown or incomplete data cannot display a false OK; zero rounded percentage alone does not mean the cartridge is exhausted.
- Unverified vendor codes remain raw and separate from calculated status. Existing warnings and BLE polling remain unchanged.
- All existing unique IDs, options, storage format, and lifetime/calendar counters retained.
- Real 48-hour tests of versions 0.3.0 and 0.4.0 recorded; new filter-status boundaries and availability transitions covered by additional offline tests.
- GitHub metadata configured for serious1812/ha-bwt-mixxo; MIT license adopted. Publication and external validation pending.

## 0.4.0 — local test release

- Nine optional per-device daily/monthly/yearly filtered, unfiltered and total consumption meters. Persistent integer-milliliter baselines, calendar resets in HA timezone, no manual entity-ID references.
- Opt-in on upgrades; default enabled on fresh setup with confirmation. Keep existing Utility Meter helpers and their history.
- English and German entity, setup and options translations completed.
- One decimal suggested for all liter sensors; native values are not rounded. Voltage remains three decimals.
- Rechargeable remote battery labels distinguish the battery from the mains-powered valve.
- Adjustable low battery, low remaining capacity, and expiry warning thresholds.
- Sanitized diagnostics and failed characteristic IDs; device status codes remain raw.
- Preserved domain, configuration entry version, original unique IDs, BLE UUIDs, order and acquisition timeouts. Manual MAC field has no installation-specific default.
- Repository structure, generic icon, tests and HACS metadata file included. Public release metadata, chosen license and external validation outstanding.

## 0.3.0

Added diagnostic and warning entities, filter expiry days, active status codes, failed-read count and optional YAML utility meters. Real hardware testing completed on one installation.

## 0.2.1 / 0.2.0

Corrected explicit German entity labels; introduced water channel mapping and derived unfiltered consumption.
