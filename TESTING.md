# Test report — 1.0.0

## Real-device results (reported by the project owner)

| Scenario | Version | Reported outcome |
| --- | --- | --- |
| Continuous 48-hour operation | 0.3.0 | Passed |
| Cloud HTTPS blocked, water drawn | 0.3.0 | Local updates continued |
| Bluetooth proxy outage and recovery | 0.3.0 and 0.4.0 | Passed |
| Home Assistant restart and automatic reconnection | 0.3.0 and 0.4.0 | Passed |
| Simulated valve power outage | 0.3.0 | Reconnected; lifetime counters retained |
| Day rollover | 0.3.0 and 0.4.0 | Passed |
| Integrated calendar counters and restart | 0.4.0 | Passed |
| Filtered and unfiltered water draw | 0.3.0 and 0.4.0 | Confirmed channel 1 is filtered, channel 2 is total |
| Upgrade while keeping existing entities/dashboard | 0.4.0 | Passed |
| 48-hour continuous operation after update | 0.4.0 | Passed |
| Device status observations | 0.4.0 | Code 2000 reported unchanged while drawing filtered/unfiltered water, in connection mode and during a firmware-upgrade attempt |

Reported devices: one BWT Mixxo with valve firmware 1.5.0+7, remote firmware 1.5.0+4, hardware 1.0.0 at the earlier test, and active ESPHome BLE proxy. The remote battery is separate from the mains-powered valve. These are owner-reported tests, not independent laboratory validation. Code 2000's official meaning is still unknown.

## Automated tests of 1.0.0

Run from the repository root:

```sh
python -m unittest discover -s tests -v
python -m compileall -q custom_components
```

39 automated tests passed locally, including the 24 previous regression tests and 15 new filter-status/installation tests. The suites exercise actual local protocol, ledger and filter-status code and coordinator/entity code with lightweight test doubles: valid and invalid BLE JSON, channel deltas, baselines, integer milliliter arithmetic, repeated samples, restored serialized state, calendar rollover, daylight-saving change, outage catch-up, backwards counters, partial reads, failed storage, missing proxy, disconnect on failed reads, options compatibility, entity IDs and precision, translations and privacy checks. Filter status tests include the strict 10%/14-day boundaries, exact zero volume, rounded zero percent, missing/invalid data, stale coordinator availability and independence from raw status codes. Syntax compilation also passed.

The test environment does not contain a running Home Assistant, its real entity registry, a physical Mixxo, or the real Bluetooth proxy. Mock tests do not validate actual HA API compatibility, Recorder behavior or HACS.

## Real 1.0.0 acceptance test — pending

- [ ] Back up installation. Keep the existing integration installed; overlay 1.0.0, restart HA.
- [ ] Confirm version 1.0.0 and all original entities/IDs still exist. Existing dashboard, options and consumption meters remain intact.
- [ ] Confirm the new filter-status sensor appears, with appropriate translated state and comparison to reported capacity/forecast.
- [ ] Check that the raw status-code sensor remains unchanged and independent.
- [ ] Disconnect BLE proxy and reconnect; verify the new sensor becomes unavailable and recovers.
- [ ] Check consumption meter persistence and day rollover again, as appropriate.
- [ ] Run a short stability check; repeat the 48-hour test if desired. Verify actual minimum HA version and Recorder statistics.
- [ ] Confirm warning / exhausted behavior when the real cartridge naturally reaches the threshold; do not modify device configuration, manipulate filter records or waste water to force a fault. Offline tests already exercise those values.
- [ ] Verify HACS and hassfest GitHub actions and a clean custom-repository installation before public promotion.
