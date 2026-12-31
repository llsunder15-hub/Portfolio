# Verified execution

- Java source compiled via the available JDK compiler module on Java 21, targeting Java 17 bytecode.
- Automated fixture and dataset assertions: PASS.
- Real dataset loaded: 541,909 rows, 539,392 accepted, 2,517 nonpositive prices excluded.
- Gross GBP 10,666,684.544; returns GBP 896,812.49; net GBP 9,769,872.054.
- Live HTTP health, audit, UK date filtering, CSV download, and malformed date HTTP 400 checks: PASS.
- JavaScript syntax validation: PASS.
- Live desktop dashboard: rendered with Chrome; date/country filter interactions passed. Mobile 390px width check passed.
