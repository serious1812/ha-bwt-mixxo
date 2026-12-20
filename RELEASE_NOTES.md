# BWT Mixxo Local 1.0.0

First public release of an unofficial, read-only Home Assistant integration for the BWT Mixxo valve.

## Highlights

- Local Bluetooth LE polling, including active ESPHome Bluetooth proxies; no BWT account or cloud connection required for polling.
- Filtered/unfiltered/total water consumption, lifetime and optional persistent daily, monthly and yearly meters.
- Filter capacity, expiry and calculated filter maintenance status.
- Rechargeable remote battery, configurable maintenance warnings, local diagnostic data, English and German translations.

## Upgrading from 0.4.0

Back up and update the integration without removing the config entry. All existing unique IDs, options and usage-meter storage are preserved. The calculated filter-status sensor appears as a separate entity; existing warnings and raw BWT status codes remain unchanged. No ESPHome configuration change or dashboard migration is required.

## Known limitations

The manufacturer status-code mapping is not yet confirmed. Code 2000 was observed in normal operation but is not assigned an official meaning. The new filter status is calculated from reported capacity and forecast, not an actual LED readout or guarantee of water safety. Only one hardware installation has been reported tested with 0.3.0 and 0.4.0. Confirm the final 1.0.0 acceptance tests and external validation before publishing these notes.

MIT-licensed community project, not affiliated with BWT.
