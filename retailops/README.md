# RetailOps | Java retail operations intelligence

**A full-stack analytics platform for a retail operations team.** Built as a portfolio project around real transactional data, not a fictional inventory generator. It answers: Which products and markets contribute net sales? How much booked value is returned? Which customers may merit retention analysis? How many units of recent demand should purchasing planners cover under an explicit lead-time scenario?
![Live dashboard preview](docs/dashboard-top.png)


## Running the application

Requires a **JDK 17+** (not just a Java runtime). No Maven, Gradle, database server or paid API is required. The original UCI data is downloaded locally (not committed to this repository). Before starting, run `bash scripts/refresh-data.sh` in Git Bash, macOS, or Linux. On Windows PowerShell, use the following commands if Git Bash is unavailable:

```powershell
Invoke-WebRequest -Uri "https://archive.ics.uci.edu/static/public/352/data.csv" -OutFile data/online_retail.csv
python -c "import gzip,shutil; shutil.copyfileobj(open('data/online_retail.csv','rb'),gzip.open('data/online_retail.csv.gz','wb'))"
Remove-Item data/online_retail.csv
```

Then, from this folder:

| Windows PowerShell | Linux / macOS |
|---|---|
| `powershell -ExecutionPolicy Bypass -File run.ps1` | `bash run.sh` |

Open **http://127.0.0.1:8080**. Supply a different port as the script argument if needed. Stop with Ctrl+C. The service binds to localhost and is intended for demonstrations, not public deployment.

Manual startup (JDK):

```sh
mkdir -p build
javac --release 17 -d build src/retailops/*.java
java -Xmx1g -cp build retailops.Server data/online_retail.csv.gz 8080
```

On Windows use PowerShell script for Java source glob expansion. The program is entirely Java for ingestion, validation, analytics and HTTP; the browser uses HTML/CSS/JavaScript.

## Architecture

```
UCI CSV.gz
  -> CsvReader (streaming quoted-field parser)
  -> RetailRepository (schema validation + row audit)
  -> immutable Transaction records (integer 0.0001 GBP)
  -> RetailAnalytics (request-local aggregators)
  -> Server (JDK HttpServer REST + static assets)
  -> responsive dashboard / CSV
```

| Component | Responsibilities |
|---|---|
| Transaction | Typed invoice, customer, dates, stock and fixed-point currency |
| CsvReader | Streaming quote, escape and line-break state machine |
| RetailRepository | Ingest, validation, cancellation policy and reconciliation |
| RetailAnalytics | Date/country filters, distinct invoice counts, returns, market and SKU rankings, customer activity segments, coverage planning |
| Server | Routing, input bounds, error responses, read-only concurrency and export |
| Json | Dependency-free JSON encoding and proper string escaping |
| RetailOpsTest | Deterministic fixture tests plus reconciliation on the complete dataset |

## Data and business results

Source: Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. [DOI 10.24432/C5BW33](https://doi.org/10.24432/C5BW33). [Dataset documentation](https://archive.ics.uci.edu/dataset/352/online+retail). Licensed CC BY 4.0. Download script repackages the source CSV losslessly as gzip. See `data/SOURCE.md`.

Full date range: 2010-12-01 to 2011-12-09. Verified on the original downloaded file:

| Measure | Value |
|---|---:|
| Source rows | 541,909 |
| Accepted priced lines | 539,392 |
| Excluded non-positive prices | 2,517 |
| Accepted lines without customer ID | 132,603 |
| Gross sales (GBP) | £10,666,684.54 |
| Returned value (GBP) | £896,812.49 |
| Net sales (GBP) | £9,769,872.05 |
| Sales invoices | 19,960 |
| Gross value returned | 8.41% |

Currency values are displayed rounded for readability; the engine retains 0.0001 GBP source precision. Distinct sales invoice numbers determine order count. All positive-priced negative quantity rows reduce net sales; canceled positive rows, zero quantity and nonpositive price rows are excluded. Missing customer identifiers are retained for sales, excluded from customer segments. The values are dataset-derived, not the company's audited financial statements.

### Dashboard

- Filter all metrics by country and inclusive date range; export the top 25 product results as CSV.
- Compare gross/net monthly trends; inspect customer activity groups and top markets.
- The recent-demand planner uses gross purchased merchandise units in up to the last 28 calendar days of the filter. Coverage target = ceil(units/day × (lead days + buffer days)); numeric-leading stock codes approximate merchandise.
- Customer segments use purchase recency relative to the filtered end date and distinct invoice frequency: at risk >90 days; loyal active ≥4 invoices and ≤90 days; recent new ≤30 days and one invoice; otherwise other active. "Recent new" means new within the selected observation window, not proven first-ever purchase.
- Data audit counts reconcile accepted and excluded rows.

## API samples

| Route | Description |
|---|---|
| GET /api/health | Readiness / number of accepted lines |
| GET /api/meta | Date range, countries and audit |
| GET /api/dashboard?from=2011-01-01&to=2011-03-31&country=United+Kingdom&lead=14&buffer=7 | Filtered analytics |
| GET /api/products.csv | Same filter options; export top 25 product records |

`curl "http://127.0.0.1:8080/api/dashboard?country=France"`

Invalid dates, unknown market and invalid lead/buffer bounds return HTTP 400. Unknown route 404; non-GET 405. No PII-level browsing or customer ID export.

## Tests

Linux/macOS: `bash test.sh`

Windows PowerShell:
```powershell
javac --release 17 -d build (Get-ChildItem src/retailops/*.java).FullName (Get-ChildItem tests/*.java).FullName
java -Xmx1g -cp build retailops.RetailOpsTest
```

Verified CSV parsing, monetary reconciliation, invoice deduplication, filtering, excluded rows, export and full real-data reconciliation. HTTP smoke tests verified health, audit, date/country filtering, CSV export and 400 errors.

## Limitations and next steps

Historical online retail transactions contain no current inventory, supplier records, actual lead times, shipping costs, cost of goods, or profit. Coverage targets are hypothetical demand estimates, not order quantities or reorder points. Duplicate-looking source lines are retained because there is no unique line identifier. Some non-merchandise bookkeeping codes appear in the sales rankings. Customer segments are rule-based and not causal. This is a local read-only analytics prototype; a production version would introduce authentication, persistent SQL storage, pagination for large exports, audit logs, observability, and data refresh jobs.

## Implementation highlights

- Built a Java retail-operations analytics application processing 541,909 real-world transaction lines, reconciling £10.67M in gross booked sales and £896.8K in returned value.
- Designed a streaming CSV parser, typed domain records, fixed-point monetary calculations, concurrent REST endpoints, dynamic dashboard and demand-coverage scenario engine.
- Validated data quality, business logic and HTTP behavior through automated tests.

