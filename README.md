# BWT Mixxo Local — 1.0.0

[Deutsch](README.de.md) · [Changelog](CHANGELOG.md) · [Test report](TESTING.md) · [Release preparation](PUBLISHING.md)

Unofficial, read-only Home Assistant custom integration for the BWT Mixxo water valve. It uses Bluetooth Low Energy (BLE) and the Home Assistant Bluetooth integration, including active ESPHome Bluetooth proxies. No BWT cloud account, device IP address, port forwarding or internet connection is required for polling. It does not control the valve or change its settings.

**Status:** first public-release candidate, prepared for GitHub/HACS. Versions 0.3.0 and 0.4.0 passed 48-hour hardware tests on one installation, as reported by the project owner. Version 1.0.0 retains that implementation and adds a calculated filter status; its new functionality has passed offline tests and still needs a short real-device acceptance check. Other Mixxo firmware/model variants have not been verified. This is not a BWT product or official integration.

## Features

- Fully local read-only BLE polling through Home Assistant or an active ESPHome proxy.
- Lifetime and optional persistent calendar water consumption meters.
- Filter maintenance status, capacity and forecast; remote-control battery and configurable warning entities.
- English and German translations, privacy-minimizing diagnostics.

## Installation

1. Set up Home Assistant Bluetooth. If using a remote proxy, enable active Bluetooth connections; e.g., ESPHome `bluetooth_proxy: { active: true }`. Merely receiving BLE advertisements is insufficient.
2. Place the proxy close enough to the Mixxo valve. Disconnect the phone BLE scanner or official app if it occupies the connection.
3. Copy **only** the directory `custom_components/bwt_mixxo` from the ZIP into the Home Assistant `/config/custom_components/` directory.
4. Restart Home Assistant. Look for BWT Mixxo in Settings → Devices & services → Add integration. Use discovery or enter the valve's actual Bluetooth MAC address (different from its Wi-Fi MAC).
5. Confirm the integration and choose whether to enable the built-in consumption meters.

Target HA version: 2026.8.3 or later (conservative distribution baseline; every supported HA version has not been independently runtime-tested). A working local active Bluetooth adapter or proxy is required. Once the public repository and release are available, add `https://github.com/serious1812/ha-bwt-mixxo` in HACS as a custom repository, category Integration, install BWT Mixxo Local, and restart HA. Default HACS listing requires a separate review. Until publication, use the manual ZIP installation above.

## Upgrade from 0.4.0 or 0.3.0

- Back up Home Assistant and the existing integration folder. Do **not** remove or re-add the integration.
- Copy the new `custom_components/bwt_mixxo` folder over the existing one and restart Home Assistant.
- The domain, configuration version, device identifier, all 26 original entity unique-ID keys and all 9 optional calendar-meter unique-ID keys are unchanged. The new filter-status entity is added separately. Existing registered entity IDs and recorder history should remain; manually assigned entity names are retained.
- Existing 0.4.0 usage-meter settings and stored totals remain unchanged. When upgrading directly from 0.3.0, integrated meters remain **disabled** until enabled. If you already use a `utility_meter` YAML package or HA helpers, leave them in place: they will continue to use their existing sources. Nothing in your YAML or dashboard is modified.
- If the integrated meters have never been enabled and you prefer them, open the integration's configuration options and enable them. They start at zero on the first successful paired lifetime reading, not at the beginning of the historical day/month/year. Run both in parallel temporarily if desired; replace dashboard references only after validating the new readings. The original meters and their historical values are not imported.
- Liter sensors suggest one decimal for display only; underlying data retains milliliter precision. Set the display precision manually in entity settings if you previously customized it. This change does not override the formatting of existing Utility Meter helpers or custom dashboard cards.

Rollback: restore the backed-up integration folder and restart. Keep your YAML meters. The same per-entry consumption storage is retained from 0.4.0; rollback does not require deleting it. Do not remove the integration merely to roll back.

## Entities

| Group | Data |
| --- | --- |
| Water consumption | Filtered lifetime, unfiltered lifetime, combined lifetime, filtered share of lifetime use |
| Optional calendar consumption | Filtered, unfiltered and total, each today, this month and this year (9 sensors) |
| Filter | Initial capacity, remaining liters and percentage, device forecast in days, expiry date, calendar days to expiry, calculated filter status |
| Remote control | Rechargeable remote battery percentage and voltage; remote firmware |
| Device and connection | Valve firmware, hardware revision, Wi-Fi signal, last visible connectable BLE advertisement RSSI, last successful characteristic read, product code |
| Status | Raw device status and active-state codes, raw water stagnation flag |
| Warnings | Low remote battery, low filter capacity, approaching/past expiry; failed read count and characteristic IDs |

The valve is mains-powered; the battery readings belong to its remote control. Warning sensors are informational and do not send notifications by themselves. Meaning of vendor status codes is not confirmed, including code 2000. Do not use this integration as a safety or leak-prevention system.

## Options

| Setting | Default | Range |
| --- | ---: | --- |
| Polling interval | 60 s | 30–3600 s |
| Remote battery warning | 20% | 0–100% |
| Filter warning | 10% | 0–100% |
| Expiry warning | 30 days | 0–365 days |
| Built-in calendar meters | On for new installs, previous setting retained on upgrades | On/off |

Warnings use a less-than-or-equal comparison. Expiry warning uses local calendar date rather than the device's remaining-days forecast. Changing options reloads the integration. English and German translation files are included; use Home Assistant's language and entity settings.

## Calculated filter status (new in 1.0.0)

This entity is separate from the raw BWT status code. It uses the latest `0402` filter reading, independently of configurable binary warnings. Its warning examples follow [the official BWT Mixxo manual, section 4.3](https://www.bwt.com/media/01/cf/6d/1727187824/Manual%20BWT%20MIXXO.pdf#page=8).

| HA state (stable value for automations) | Meaning |
| --- | --- |
| `ok` | All three inputs valid; remaining volume positive, percentage at least 10%, and forecast at least 14 days |
| `warning` | Reported remaining percentage below 10%, or device forecast below 14 days |
| `replacement_required` | Exact reported remaining volume is zero (highest priority) |
| `unavailable` | Poll failed or no sufficiently valid filter data; never substitute zero for missing values |

A rounded percentage of 0% alone or a forecast of zero days does not prove that the exact remaining volume is zero. A known warning or exact zero remains actionable even if another field is missing. Otherwise missing or invalid fields cannot produce OK. Display names and state captions are translated; automation states remain the English keys above. The existing independently configurable warning binary sensors are unchanged.

The status is a calculated maintenance indicator, not a readout of the physical LED, a decoded manufacturer error code or a drinking-water safety determination. Actual LED behavior at a depleted cartridge has not been tested for this integration. The raw `devState` / `activeStates` remain available; 2000 was observed during normal operation and several user-triggered modes, but its official meaning is not known.

## Consumption accuracy and storage

Channel 1 represents filtered water. Channel 2 represents all water; unfiltered consumption is their difference. Raw volumes are in milliliters. Every calendar counter uses the difference between complete valid lifetime readings, with the first reading acting as a baseline. No historical consumption is guessed. All arithmetic is performed in integer milliliters, using Home Assistant's local time zone for calendar periods.

The nine counters are stored per config entry through Home Assistant Storage, independent of entity IDs or recorder retention. Data is saved when the baseline or period totals change. A repeated reading adds nothing. Missing readings do not add water; counters are unavailable until a valid paired reading and successful storage update. Following an outage, the net positive delta is allocated to the period in which it is next observed. A gap across a period boundary cannot be split retrospectively. If a hardware counter goes backwards or the unfiltered difference decreases, the integration preserves the accumulated period values, skips that ambiguous increment and takes the new sample as baseline. Diagnostics include the number of such discontinuities. A temporary disable/re-enable retains the stored baseline and can include water used meanwhile in the first observed period. Removing the integration explicitly removes its private ledger. Changing the HA timezone may reset the visible calendar buckets.

For the Home Assistant water dashboard, use only the lifetime total OR the filtered plus unfiltered lifetime totals, not all three. The new calendar sensors are for consumption over specific periods; do not sum overlapping time periods or old and new meters.

## Troubleshooting

- Make sure the Bluetooth proxy reports a connectable device and supports active connections.
- Disconnect other BLE clients and wait for the next polling cycle.
- If some characteristics cannot be read, affected entities become unavailable. Successful readings from other characteristics still update.
- The last-success timestamp represents any successful characteristic, not necessarily every one.
- Download integration diagnostics for support. The integration does not include Wi-Fi SSID, MAC, IP address, product code, IoT ID, raw BLE payload or usage amounts in its diagnostics payload. Inspect downloaded diagnostics before sharing, since HA may include its own general system metadata.
- Original status codes remain uninterpreted until the manufacturer confirms a mapping.

## Technical references

- [Home Assistant entity translations](https://developers.home-assistant.io/docs/core/integration-quality-scale/rules/entity-translations/)
- [Sensor classes and display precision](https://developers.home-assistant.io/docs/core/entity/sensor/)
- [HACS integration requirements](https://www.hacs.xyz/docs/publish/integration/)

No BWT logos or product photographs are redistributed. The included generic water-drop icon is community artwork. BWT and Mixxo are names of their respective owner. Licensed under [MIT](LICENSE). See [release preparation](PUBLISHING.md) for the remaining publication and validation steps.
