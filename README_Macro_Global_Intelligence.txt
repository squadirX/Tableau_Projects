CAPITAL MARKET BD MACRO & GLOBAL INDEXES MASTER IMPLEMENTATION README
Version: 2.0 Prepared: 2026-11-27 Status: CONTROLLED IMPLEMENTATION PLAN
— LIMITED MACRO UI PATCH ALREADY APPLIED; FULL REDESIGN AND DATA
INTEGRATION NOT COMPLETE

DOCUMENT CONTROL

Canonical filename: README_Macro_Global_Intelligence.txt

Intended project location: C:_Market_BD_Macro_Global_Intelligence.txt

This document is the working source of truth for future work on the
Macro & Global Indexes page. At the start of every work session, read
this file first. At the end of every session, update the status,
progress log, test evidence, known issues and next steps in this same
file. Preserve earlier progress entries; append new entries rather than
replacing history.

IMPORTANT FILE-HANDLING LIMITATION

This revised document is supplied as a replacement copy with the same
filename. ChatGPT cannot directly write to the user’s Windows C: drive
from this conversation. Save/replace the existing file at the intended
project location using this file. Do not create a second permanent
README with a different name.

No implementation is authorized by this document alone. Follow the
approval gates in Section 3.

====================================================================== 1.
PURPOSE AND TARGET
======================================================================

Upgrade only the existing “Macro & Global Indexes” page in the
Capital_Market_BD application into a Global Macro, Commodities,
Currencies, Futures, Forecast and Portfolio Intelligence Center.

The page should support: - Global and regional market monitoring. -
Country and index comparisons. - Commodities and currency
intelligence. - Futures contract structure and properly labelled
forecasts/scenarios. - Central-bank, Federal Reserve, bond and debt
intelligence. - Country-level and Bangladesh economic analysis. -
Evidence-based links between global developments and Bangladesh. -
Analysis of the user’s actual portfolio and verified company
exposures. - Historical data, source freshness, data quality and
traceable reporting. - Filter-driven Intelligent Reports. -
Expand/collapse sections and individual card/table/chart zoom.

The design must remain usable on the user’s existing desktop layout and
consistent with the current application.

======================================================================
2. PROJECT LOCATION, FILES AND PRESERVATION RULES
======================================================================

Expected project folder: C:_Market_BD

Main Python source: C:_Market_BD_analyzer_complete.py

Other known project files: - dashboard.html - RUN_CAPITAL_MARKET.bat -
portfolio.db - requirements.txt - pdfs
- backups
- docs
- archive

These are previously identified paths, not proof that they still exist.
Confirm the current folder and files before each implementation session.

Mandatory invariants: 1. Preserve BASE_DIR exactly as it currently
exists: BASE_DIR = os.path.dirname(os.path.abspath(file)) 2. Do not
change Windows paths, path resolution, working-directory logic or
launcher behavior. 3. Do not change unrelated dashboard pages, tabs,
cards, layouts, styling, routes, APIs, data pipelines or functions. 4.
Work only on the existing Macro & Global Indexes page and the minimum
shared support code strictly required for it. 5. Remove the 16
duplicated global-index cards from the Macro page only, if inspection
confirms those are the requested duplicate instances. Do not remove
equivalent cards from other pages. 6. Preserve existing Gold, Silver,
WTI Oil and USD/BDT cards elsewhere. 7. Do not rename existing project
files without explicit approval. 8. Do not push, commit or publish to
GitHub. 9. Do not create unnecessary folders, helper files or duplicate
documentation. 10. Never overwrite the only copy of a source file. 11.
Never delete portfolio PDFs, database records, backups or user data. 12.
Do not run legacy scripts known to risk deleting PDFs or importing
obsolete modules. In particular, do not run patch_parser.py unless its
behavior has been independently inspected and explicitly approved. 13.
The Python source is authoritative where it generates dashboard.html. Do
not patch only the generated HTML if the source template is the actual
origin.

Before every code edit: - Inspect the current source and exact target
page boundaries. - Identify the page-rendering function, template, CSS,
JavaScript and data dependencies. - Locate the 16 duplicate index cards
and confirm their page-specific boundaries. - Record file size and
SHA-256 where practical. - Create a timestamped backup inside the
existing project backup folder. - Apply a minimal targeted patch. - Run
syntax and scope checks. - Report exact files and sections changed. -
Keep the backup until the user accepts the result.

======================================================================
3. APPROVAL GATES AND WORKING METHOD
======================================================================

The work is divided into controlled stages.

GATE A — INSPECTION - Read this README. - Confirm project path and
files. - Inspect the current Macro page and its dependencies without
editing. - Produce a concise page map and identify the 16 duplicate
cards. - Report risks, dependencies and data-source feasibility. - Wait
for user approval before making a new code change.

GATE B — UI DESIGN - Build the approved Macro-page UI only. - Use honest
empty/unavailable states until real data is integrated. - Do not add
sample market values, sample portfolio holdings or fake timestamps. -
Run UI and syntax checks. - Ask the user to launch the dashboard and
review the page. - Wait for explicit user approval before live data
integration.

GATE C — DATA SOURCE AND INTEGRATION - Verify provider access, source
identifiers, licensing, authentication, rate limits and timestamps. -
Integrate one workstream at a time. - Keep actual observations, market
quotes, futures, official forecasts, third-party forecasts and internal
scenarios separate. - Do not claim a source is live unless its provider
behavior supports that label.

GATE D — INTELLIGENCE AND PORTFOLIO - Build analysis only from verified
inputs. - Inspect the actual portfolio database schema before mapping
holdings, industry, market value, cost, returns or weights. - Never
infer missing company classification or portfolio values. - Clearly mark
estimates and indirect exposure, with supporting evidence and
methodology.

GATE E — RELEASE - Complete all relevant tests. - Confirm no unrelated
pages or paths changed. - Keep backups. - Update this README with exact
evidence. - Provide a concise completion report and return the updated
README.

A request to revise this README is not, by itself, authorization to edit
application source code.

======================================================================
4. ABSOLUTE DATA INTEGRITY AND SOURCE RULES
======================================================================

No fabricated, synthetic, hardcoded, placeholder or illustrative values
may appear as actual dashboard data.

Never invent: - Market prices, FX rates, yields, GDP, inflation,
unemployment or forecasts. - Portfolio holdings, market values, cost
values, returns or industry weights. - Historical observations, futures
contracts, contract expiries or volume. - Analyst consensus, Fed
probabilities, market expectations or confidence intervals. - Provider
timestamps, release dates or fetch timestamps.

If a value cannot be retrieved and validated, show an honest state such
as: UNAVAILABLE, NOT UPDATED, DELAYED, STALE, NOT COVERED, NOT
CONNECTED, NOT VERIFIED or INSUFFICIENT DATA.

A blank/unavailable value is better than a fabricated value.

Distinguish visually and semantically: - Actual official observation. -
Market quote or benchmark price. - Exchange-listed futures contract. -
Official institutional forecast. - Published third-party
forecast/consensus. - Internal model projection. - Scenario analysis. -
Analytical interpretation.

A forecast is not an observation. A futures quote is not a guaranteed
future spot price. A dashboard refresh does not make a quote LIVE. Local
fetch time is not provider quote time.

For each series, store/show as available: - Provider/source name. -
Direct source URL or series identifier. - Provider observation/quote
timestamp. - Last successful fetch timestamp. - Frequency. - Units and
currency. - Historical coverage start/end. - Data status and freshness
threshold. - Methodology/calculation description. - Release date and
revision status for economic releases.

Use only official, licensed, permitted or otherwise authorized access.
Never bypass paywalls, API restrictions, authentication or data
licenses.

Preserve provider timestamps and fetch timestamps separately. Preserve
last-known-good data when a fetch fails, but mark it STALE when
appropriate. Do not overwrite valid history with empty/error responses.

======================================================================
5. TARGET PAGE INFORMATION ARCHITECTURE — 12 MAIN AREAS
======================================================================

The final Macro page navigation should cover these 12 areas:

1.  Global Economic Overview
2.  Commodity Intelligence
3.  Futures & Forecast Center
4.  USD & Currency Intelligence
5.  Central Bank & Fed Decision Intelligence
6.  Global Bond & Debt Intelligence
7.  Country & Regional Economic Intelligence
8.  Bangladesh Economic Intelligence
9.  Portfolio Intelligence & Investment Impact
10. Global Risk & Market Sentiment
11. Historical Data & Forecast Engine
12. Data Sources & Freshness Monitor

Use a tab-based or section-based interface. Avoid overcrowding. Use
consistent KPI cards, tables, charts, filters, source labels and
expandable detail panels.

The following approved design features apply throughout the relevant
Macro page: - Region and country selectors. - Section-specific
filters. - Functional filtering; no decorative controls. -
Expand/Collapse for sections. - Expand All and Collapse All. -
Individual Zoom In/Zoom Out for cards, tables, charts, heatmaps and
report panels. - Zoom should enlarge only the selected item, preferably
in an overlay/expanded view, and restore the original layout when
closed. - Filter-driven Intelligent Market Report. - Data
confidence/quality and source freshness indicators.

The top-level page heading and subtitle approved by the user: Heading:
Macro & Global Markets Intelligence Subtitle: Global Indices •
Commodities • FX • Economic Indicators • Market Trends

The main dashboard heading outside this page must remain unchanged.

======================================================================
6. REGION AND COUNTRY UNIVERSE
======================================================================

Initial region selector: - All Regions - South Asia - North America -
Europe - Latin America - East Asia - Middle East & Africa

Initial country universe:

South Asia: - Bangladesh - India - Pakistan - Sri Lanka - Nepal

North America: - United States - Canada - Mexico

Europe: - United Kingdom - Germany - France - Italy - Switzerland - Euro
area

East Asia: - China - Japan - Taiwan - South Korea - Hong Kong

Latin America: - Brazil - Argentina - Chile - Colombia

Middle East & Africa: - Saudi Arabia - United Arab Emirates - South
Africa - Egypt

Country and index availability must be verified before a country/index
is presented as supported. The list is a target coverage universe, not a
claim that every series is currently available.

Examples of candidate indices (verify exact provider symbols and access
before use): - Bangladesh: DSEX, DS30, DSES. - India: NIFTY 50,
SENSEX. - Pakistan: KSE-100. - Sri Lanka: ASPI, S&P SL20. - Nepal:
NEPSE. - USA: S&P 500, NASDAQ Composite, Dow Jones, Russell 2000. -
Canada: S&P/TSX Composite. - UK: FTSE 100. - Germany: DAX. - France: CAC
40. - Brazil: IBOVESPA. - Japan: Nikkei 225. - Hong Kong: Hang Seng. -
China: SSE Composite.

The country selector should show only relevant supported indices for the
selected country. Support one-country and multi-country comparison where
comparable data exists.

======================================================================
7. GLOBAL ECONOMIC OVERVIEW
======================================================================

Indicators to consider, subject to source availability: - Global and
regional GDP growth. - Inflation. - Policy interest rates. - Trade
growth and trade balance. - Government debt and debt-to-GDP. -
Unemployment. - Manufacturing and services activity / PMI. - Industrial
production. - Recession and expansion indicators. - Global financial
conditions.

Requirements: - Show country/region, observation period, unit and
source. - Distinguish actual data from official forecasts. - Support
country/region comparisons. - Show historical trends and release
frequency. - Do not calculate a global aggregate unless its method,
weights and inputs are documented. - Do not compare incompatible
definitions as if equivalent.

======================================================================
8. COMMODITY INTELLIGENCE
======================================================================

Commodity groups:

A. Precious metals: Gold, Silver, Platinum, Palladium.

B. Energy: WTI Crude, Brent Crude, Natural Gas, Coal, Uranium.

C. Industrial metals: Copper, Aluminium, Nickel, Zinc, Iron Ore.

D. Agriculture: Wheat, Rice, Corn, Soybeans, Sugar, Coffee, Cocoa.

E. Other: Cotton, Rubber, Fertilizers, where reliable data exists.

For each commodity, support as many of the following as the source
provides: - Current spot/benchmark price. - Price change and return over
supported periods. - Historical price series. - Nominal and
inflation-adjusted series. - Supply, demand, production, consumption and
inventories. - Relevant producing/consuming countries. - Major price
drivers and documented supply disruptions. - Units, contract
specifications and currency. - Source, quote time, fetch time and
coverage.

Historical period controls: 10 years, 25 years, 50 years, 100 years,
Maximum Available and Custom Date Range.

Not every commodity has 100 years of reliable digital data. Display
actual coverage. Never extrapolate or invent missing values.

======================================================================
9. FUTURES AND FORECAST CENTER
======================================================================

For supported commodities and financial instruments: - Identify the
actual exchange/provider contract. - Show contract month/year, expiry
and contract specifications. - Show spot/benchmark price separately from
futures prices. - Build a futures curve only from actual listed
contracts. - Calculate contango/backwardation only when contract data is
comparable. - Show spreads only when contracts are comparable. - Include
open interest/volume only when permitted, licensed data exists.

Forecast categories: 1. Official institutional forecast. 2. Published
analyst/consensus forecast. 3. Internal statistical/model projection. 4.
Scenario analysis (bull/base/bear).

Possible horizons: 3 months, 6 months, 1 year and 2 years, only where
the method and input data support them.

Every forecast must show: - Source or model name/version. - Forecast
creation/update date. - Input data cutoff date. - Assumptions and
limitations. - Range/uncertainty where methodologically justified. -
Historical forecast accuracy when measurable. - Explicit statement that
it is not guaranteed.

Never call a futures quote a forecast. Never invent probabilities or
confidence intervals.

======================================================================
10. USD STRENGTH AND CURRENCY ROOT-CAUSE ANALYSIS — PRIORITY
======================================================================

Track, subject to data rights and availability: - DXY. - USD/BDT,
USD/CAD, USD/JPY. - EUR/USD, GBP/USD. - USD/CNY, USD/TWD, USD/KRW,
USD/INR. - Other relevant pairs where justified.

Potential USD drivers: - Federal Reserve policy rate and expected policy
path. - US Treasury 2Y, 10Y and real yields. - Yield differentials
versus other economies. - CPI, Core CPI, PCE and inflation
expectations. - Nonfarm payrolls, unemployment, wages and jobless
claims. - GDP, retail sales, industrial production and PMI. - US fiscal
position, Treasury issuance and debt indicators. - Trade/current-account
balance. - Global reserve composition and dollar demand. - Capital flows
and international investment data. - Safe-haven demand and geopolitical
risk. - Relative growth and policy outlook in Europe, China and Japan.

Root-cause analysis: - Compare actual release with previous value and
market expectation only when a reliable expectation source exists. -
Show release date and the currency-market reaction window. - Explain
whether evidence is consistent with dollar strength/weakness. - Do not
claim causation from correlation alone. - Distinguish direct
observations from interpretation. - Cite the specific series, source or
event supporting each finding. - Support historical event studies around
major releases. - State “INSUFFICIENT EVIDENCE” when the evidence is
inadequate.

======================================================================
11. CENTRAL BANK AND FED DECISION INTELLIGENCE
======================================================================

Track: - Federal Reserve (USA). - People’s Bank of China. - Bank of
Japan. - European Central Bank. - Bank of England. - Bank of Canada. -
Reserve Bank of India. - Bangladesh Bank.

For the Federal Reserve: - Official FOMC meeting calendar. - Historical
decisions and target-rate ranges. - Hike/cut/hold history. - Official
statements and minutes. - Press conference material. - Summary of
Economic Projections/dot plot when published. - Market expectations only
with verifiable source and timestamp. - Market reaction before/after
decisions.

Future meeting analysis: - Scheduled date from official calendar. -
Market-implied expectations only from a verifiable source. -
Cut/hold/hike scenarios labelled as scenarios. - Recalculate after new
official releases or market data. - Keep Fed decisions separate from
market expectations.

Never hardcode future meeting outcomes or assume a rate change.

======================================================================
12. GLOBAL BOND AND DEBT INTELLIGENCE
======================================================================

Track where available: - US Treasury 2Y, 5Y, 10Y and 30Y yields. - Yield
curve and 2Y–10Y spread. - Real yields and inflation breakevens. -
Government bond yields by selected country. - Sovereign debt and
debt-to-GDP. - Corporate credit spreads. - Credit-risk indicators. -
Debt issuance and refinancing pressure.

Explain yield-curve inversion and bond stress using actual observations
and documented definitions.

======================================================================
13. COUNTRY AND REGIONAL ECONOMIC INTELLIGENCE
======================================================================

Support comparison of selected countries and regions.

Comparison indicators: - GDP growth and size. - Inflation. - Policy
rate. - Government debt. - Currency. - Trade balance. -
Exports/imports. - Foreign reserves. - Unemployment. -
Manufacturing/industrial production. - Relevant demographic/productivity
indicators.

USA vs China receives special attention: - GDP and growth. - Inflation
and monetary policy. - Trade and tariffs. - Manufacturing and industrial
output. - Technology and semiconductor competition. - Supply chains. -
Foreign investment and capital flows. - Currency and reserves. -
Taiwan-related geopolitical risk.

Do not present incomparable definitions as directly equivalent. Show
units, frequency, source and methodology.

======================================================================
14. BANGLADESH ECONOMIC INTELLIGENCE
======================================================================

Track subject to reliable official data: - GDP and sector growth. - CPI
and food inflation. - Policy rates and money/credit indicators. -
USD/BDT exchange rates. - Foreign exchange reserves, with the applicable
reserve definition. - Remittances. - Export earnings and imports. -
Current account and balance of payments. - Government debt and fiscal
position. - Banking-sector indicators. - Foreign direct investment. -
Relevant energy and food import prices.

Potential transmission channels to analyze: - Oil/energy prices ->
import bill, fuel cost and inflation. - Dollar strength -> exchange-rate
and import-payment pressure. - Gold -> import and domestic-market
effects. - Cotton -> textile and garment input costs. - Food commodities
-> food inflation. - Global rates -> capital flows and financing
conditions.

For each impact, identify the transmission mechanism and supporting
data. Do not claim that a global price move automatically causes a
specific local outcome.

======================================================================
15. PORTFOLIO INTELLIGENCE AND INVESTMENT IMPACT
======================================================================

Use only the user’s real portfolio holdings and verified company data.

Before implementation: - Inspect the actual portfolio.db schema and
relevant backend calculations. - Confirm how holdings, quantity, cost,
market value, industry, gain/loss and returns are stored or
calculated. - Do not assume field names or database structure. -
Preserve existing database structure unless a separately approved
migration is essential.

Potential analysis: - Sector/industry exposure. - Currency exposure. -
Commodity input/output exposure. - Interest-rate sensitivity. -
Import/export exposure. - Country and supply-chain exposure. -
Concentration and macro risk. - Bull/base/bear stress scenarios. -
Historical sensitivity where sufficient data exists.

For each holding: - Explain exposure mechanism. - Use actual company
disclosures and financial statements. - Distinguish direct exposure from
indirect/estimated exposure. - Show source and date. - Do not invent
holdings, weights, market values or company sensitivities. - If
portfolio data is unavailable, show UNAVAILABLE; never create a sample
portfolio.

Industry weight, only when verified data supports the calculation:
Industry Weight % = Industry Total Market Value / Total Portfolio Market
Value * 100

Unknown industry must be classified as UNCLASSIFIED, not guessed.

This is research support, not a guarantee of investment outcomes.

======================================================================
16. GLOBAL RISK AND MARKET SENTIMENT
======================================================================

Potential indicators: - VIX and other permitted volatility indicators. -
Financial conditions. - Credit stress. - Geopolitical risk. - Trade
restrictions and tariffs. - Shipping and supply-chain disruption. -
Energy/commodity supply risk. - Recession indicators. - Market
breadth/sentiment where licensed data exists.

Potential news/research sources include Bloomberg, Reuters, CNBC, Wall
Street Journal and CNN Business, subject to access and licensing.

Keep news separate from verified statistical data. For each news item,
show: - Headline and publisher. - Publication time. - Link to original
report. - Key reported event. - Related official data, if any. -
Analysis/interpretation clearly labelled.

Do not scrape or reproduce paywalled content without authorization. Do
not treat opinion articles as official data releases.

======================================================================
17. HISTORICAL DATA AND FORECAST ENGINE
======================================================================

Shared controls: - Country/region. - Commodity/asset. - Date range. -
Historical horizon. - Frequency. - Currency and units. - Nominal/real
(inflation-adjusted), where appropriate.

Historical horizons: 10Y, 25Y, 50Y, 100Y, Maximum Available, Custom.

Frequency: Tick/intraday/daily/weekly/monthly/quarterly/annual, as
supported.

Forecast engine: - Actual observations remain separate from forecast
values. - Store model name/version and input series. - Record forecast
creation time and input-data cutoff. - Show assumptions and
limitations. - Evaluate forecasts against later actual values. - Never
fill missing observations with invented values. - Avoid misleading
comparisons across different base years, currencies, units or
statistical definitions.

======================================================================
18. FILTERS, REPORTS, COLLAPSE AND ZOOM
======================================================================

A. Section-specific filters

Global indices: Region, Country, Index, Time Period, Frequency.

Commodities: Commodity Group, Commodity, Currency, Time Period,
Frequency.

Futures/Forecasts: Underlying Asset, Exchange/Provider, Contract Month,
Expiry, Forecast Type, Horizon.

Currencies: Currency Pair, Base/Quote Currency, Time Period.

Economic indicators: Country, Region, Indicator, Reporting Period,
Frequency.

Central banks: Central Bank, Meeting/Decision, Date Range, Decision
Type.

Bonds: Country, Instrument, Maturity, Yield Type, Time Period.

Portfolio: Industry, Sub-industry, Holding, Weight, Return, Exposure
Type.

Intelligent Reports: Region, Country, Category, Time Period, Report
Type.

All controls must be functional. A filter must update its relevant
cards, tables, charts and report. Do not add decorative/inert controls.

B. Filter actions - Apply Filters. - Reset Filters. - Save Filter View,
only if persistence is implemented and approved. - Export Filtered Data,
only after export scope and data validation are approved.

C. Intelligent Market Report

Generate a filtered report containing, where evidence supports it: 1.
Market Overview. 2. Performance Analysis. 3. Industry Analysis. 4.
Economic Impact. 5. Risk Assessment. 6. Bangladesh Impact. 7. Portfolio
Impact. 8. Key Findings. 9. Data Gaps and Confidence.

Every claim must be supported by traceable data. If evidence is
insufficient, state INSUFFICIENT DATA or INSUFFICIENT EVIDENCE. Separate
observations from interpretation and scenarios.

D. Expand/Collapse - Every major section should be collapsible. -
Provide Expand All and Collapse All. - Collapsing a section must not
erase its data or filter state.

E. Individual Zoom - Every relevant card, table, chart, heatmap,
economic indicator, portfolio analysis panel, report and data-quality
table should have a top-right Zoom In/Zoom Out control. - Zoom should
enlarge only the selected item. - A second click/close action restores
the original size and position. - Prefer an overlay/expanded view so the
normal page layout is not disrupted. - Ensure controls work with
keyboard and desktop interaction where practical.

F. Export Potential formats: - PDF Intelligence Report. - Excel
Analysis. - Filtered Market Tables. - Industry Exposure Report. -
Regional Comparison Report.

Do not implement Save View or Export until the scope, file destination
and behavior are explicitly approved. Exports must contain only real
retrieved or clearly labelled calculated data.

======================================================================
19. DATA SOURCE REGISTER AND UPDATE SYSTEM
======================================================================

Candidate official sources: - Federal Reserve and FRED. - US Bureau of
Labor Statistics (BLS). - US Bureau of Economic Analysis (BEA). -
Statistics Canada. - Bank of Canada. - World Bank. - International
Monetary Fund (IMF). - Asian Development Bank (ADB). - OECD. -
Bangladesh Bank. - Bangladesh Bureau of Statistics (BBS). - People’s
Bank of China. - European Central Bank. - Bank of Japan. - Bank of
England.

Candidate market/exchange/research sources: - CME Group. - ICE. -
LBMA. - TradingView. - Investing.com. - Bloomberg. - Reuters. - CNBC. -
Wall Street Journal. - CNN Business.

These are candidates, not confirmed integrations. Before use, record: -
Source name and official URL. - API/feed/download method. -
Authentication requirement. - License/access restrictions. - Supported
series. - Update frequency. - Rate limits, if known. - Provider
timestamp availability. - Reliability and fallback source. - Last
successful fetch and last error.

Data statuses: - LIVE: genuinely streaming/near-real-time according to
provider. - UPDATED: a new valid observation/release was retrieved. -
DELAYED: provider explicitly supplies delayed data. - STALE: latest
available observation exceeds the defined freshness threshold. -
UNAVAILABLE: no valid data could be retrieved. - NOT COVERED: no
supported source/series is configured. - NOT VERIFIED: source/value has
not been validated.

Refresh rules: - Use provider-supported streaming or polling for market
feeds. - Use event/release-aware checks for official economic data. - Do
not poll low-frequency series every few seconds. - Use caching, retries,
backoff and rate-limit handling. - Preserve last-known-good data and
label STALE when appropriate. - Do not overwrite valid history with
errors or empty responses. - Keep provider observation time separate
from fetch time. - Refresh dependent calculations when inputs change. -
Show source errors transparently.

“Dynamic” means the dashboard retrieves updated data when the provider
publishes or serves it. It does not mean every source changes every
second. Update speed is constrained by provider, release schedule, API,
license and network availability.

======================================================================
20. IMPLEMENTATION ORDER
======================================================================

Recommended phased order:

Phase 1 — Inspect current page and create a safe page map. Phase 2 —
Identify and remove only the 16 duplicate index cards from the Macro
page. Phase 3 — Build the 12-area navigation and responsive page layout.
Phase 4 — Implement functional region, country, index, period and
section-specific filters. Phase 5 — Implement Expand/Collapse, Expand
All/Collapse All and per-item Zoom. Phase 6 — Build the Data Source
Register and freshness framework. Phase 7 — Integrate core official
macroeconomic data. Phase 8 — Integrate commodity current and historical
data. Phase 9 — Integrate verified futures contracts and
forecast/scenario tools. Phase 10 — Build USD root-cause and currency
intelligence. Phase 11 — Build central-bank and Fed decision
intelligence. Phase 12 — Build bond/yield and debt intelligence. Phase
13 — Build country comparisons, prioritizing USA and China. Phase 14 —
Build Bangladesh economic intelligence. Phase 15 — Inspect actual
portfolio database and connect real portfolio exposure analysis. Phase
16 — Add global risk/news intelligence. Phase 17 — Build evidence-based
Intelligent Market Reports. Phase 18 — Complete validation,
documentation and release.

Dependencies may change the order, but scope restrictions and
data-integrity rules must never be relaxed.

======================================================================
21. TESTING, SAFETY AND RELEASE CHECKLIST
======================================================================

Before release, perform and record applicable checks:

Code and scope: - Python syntax/compile verification. - JavaScript
syntax verification for changed scripts. - Validate every new API
response and schema. - Confirm BASE_DIR unchanged. - Confirm Windows
path logic unchanged. - Confirm only approved files/sections changed. -
Confirm the 16 duplicates were removed only from the target page. -
Confirm other pages and existing cards are unchanged. - Compare file
size/hash and inspect the patch/diff.

Data: - Validate units, timestamps, time zones and missing values. -
Verify source links and provider timestamps. - Verify fetch timestamps
are separate. - Verify freshness states and error handling. - Verify
historical coverage. - Verify actual, forecast, futures and scenario
values are distinct. - Verify no fabricated/static values appear as
actual data. - Verify no failed fetch overwrites last-known-good
history.

UI and behavior: - Verify every filter changes the intended data. -
Verify charts use selected series and date range. - Verify
Expand/Collapse and Expand All/Collapse All. - Verify each Zoom control
expands and restores the correct item. - Verify report output responds
to selected filters. - Verify unavailable/stale/not-covered states. -
Verify desktop layout and page navigation. - Verify other dashboard tabs
remain unchanged.

Operational: - Test dashboard startup. - Test target page in browser. -
Keep backup until user accepts the result. - Record exact PASS/FAIL
evidence; never mark a task complete without evidence.

======================================================================
22. CURRENT PROJECT BASELINE AND VERIFIED HISTORY
======================================================================

Project path previously identified: C:_Market_BD

Main source previously identified: C:_Market_BD_analyzer_complete.py

Important path invariant: BASE_DIR =
os.path.dirname(os.path.abspath(file))

Existing known source facts from earlier inspection: - Macro tab was
located in the embedded HTML template in ucb_analyzer_complete.py. - The
old Macro tab was followed by the Heatmap tab. - The backend generates
dashboard.html from the Python source template. - Existing macro quote
endpoint was identified as http://127.0.0.1:8769/api/macro-quotes. -
Existing macro quote logic referenced Gold XAU/USD, Silver, WTI Oil and
USD/BDT. - Existing macro quote refresh function was identified as
syncMacroCards(), with a 15-second polling interval. - These facts must
be rechecked against the current source before future edits.

Prior UI patch evidence (2026-11-27): A limited Macro-tab HTML patch was
successfully applied by the user.

Backup: C:_Market_BD_analyzer_complete_MacroUI_20261127_211113.py

Backend SHA-256 after that patch:
B11A087EEB90D35AC4004D54F3B79AC9749982A762C75545560343BC8894171B

Backup SHA-256:
A6D25AF4C396F8B1BBBDB9FE6F0CBB8EAC3CAD3D2F6A6B114DDE8B5B851B16B9

Recorded checks from user’s PowerShell output: - Backup: PASS. - Python
syntax: PASS. - BASE_DIR unchanged: PASS. - Six UI sections: PASS. -
Macro tab only: PASS. - Backup hash: PASS. - Live data integration: NOT
performed.

That patch replaced the old Macro-tab content with six initial UI
shells: 1. Global Equity Indices. 2. Commodities. 3. FX. 4. Macro
Indicators. 5. Market Analysis & Charts. 6. Data Source & Quality
Monitor.

The patch did not integrate new live data and did not complete the
12-area architecture. The browser visual review/screenshot result was
not recorded in the available project history.

The approved page heading/subtitle are: Macro & Global Markets
Intelligence Global Indices • Commodities • FX • Economic Indicators •
Market Trends

No evidence is currently recorded that this heading/subtitle was patched
into the source.

The 16 duplicate global-index cards have not yet been confirmed as
removed. This must be inspected; do not assume completion.

The region/country filtering, section-specific filters, Intelligent
Report, Expand/Collapse, Zoom, futures/forecast and broader data
integrations are not yet implemented unless verified in the current
source.

======================================================================
23. CURRENT STATUS — 2026-11-27
======================================================================

Overall status: - Planning specification revised and consolidated. -
Limited six-section Macro UI patch applied and syntax-checked. - Full UI
design not yet completed or visually approved. - Live data integration
not started. - Portfolio schema mapping not started. - Final acceptance
criteria not met.

Confirmed completed: - Master requirements consolidated into this
README. - Scope and preservation rules documented. - Data-integrity
requirements documented. - Twelve target page areas defined. -
Regional/country universe documented. - Filter, report, collapse and
zoom requirements documented. - A limited six-section Macro UI patch was
applied. - User-provided PowerShell verification output recorded as PASS
for backup, syntax, BASE_DIR and Macro-only scope.

Not completed / not verified: - Current project folder and source file
re-confirmation. - Current page structure re-inspection. -
Identification of all 16 duplicate cards. - Removal of those 16 cards
from the Macro page only. - Full 12-area UI implementation. -
Region/country and section-specific functional filters. -
Expand/Collapse and Zoom implementation. - Intelligent Report
implementation. - Browser visual review and user acceptance of the
current six-section patch. - Data source licensing/access checks. - Live
market/economic data integration. - Futures and forecast integrations. -
USD root-cause analysis. - Fed/central-bank intelligence. - Bond/debt
intelligence. - Bangladesh economic data integration. - Portfolio
database schema inspection and real portfolio mapping. - Risk/news
intelligence. - Full final validation and release.

Known issues/blockers: - Current source may have changed since the
recorded hash; re-check before editing. - Some market and economic
sources may require API keys, paid subscriptions or licensed access. -
Historical coverage differs by instrument and provider. - Market data
may be delayed or unavailable. - Portfolio industry classification and
company exposure require verified source mapping. - Browser-level visual
verification of the last UI patch is not recorded.

Exact next action: 1. Confirm C:_Market_BD and the current source file
exist. 2. Read this README and inspect the current source without
editing. 3. Record current source size and SHA-256. 4. Map the exact
Macro page boundaries, rendering function/template, CSS/JS and data
dependencies. 5. Identify all 16 duplicate index cards on the Macro page
and confirm equivalent cards elsewhere. 6. Produce a concise inspection
report and minimal-change plan. 7. Wait for the user’s approval before
the next source-code edit.

======================================================================
24. DAILY PROGRESS LOG — APPEND ONLY
======================================================================

[2026-11-27] SESSION 00 — INITIAL MASTER PLAN Completed: - Consolidated
the original requirements into a master plan. - Defined target page
areas, workstreams, data-integrity rules, implementation order and
acceptance criteria.

Files changed: - Original planning README only. - No application source
code changed in this session.

Tests: - Not applicable.

Next: - Inspect the current Macro page without editing.

[2026-11-27] SESSION 01 — LIMITED MACRO UI PATCH Completed: - User
applied a targeted patch to the Macro tab in ucb_analyzer_complete.py. -
Replaced the old Macro tab content with six UI sections: Global Equity
Indices, Commodities, FX, Macro Indicators, Market Analysis & Charts,
and Data Source & Quality Monitor. - User’s verification output reported
backup, Python syntax, BASE_DIR, six UI sections, Macro-only scope and
backup hash checks as PASS. - Live data integration was not performed.

Files changed: - C:_Market_BD_analyzer_complete.py - Timestamped backup
created: C:_Market_BD_analyzer_complete_MacroUI_20261127_211113.py

Hashes: - Patched source:
B11A087EEB90D35AC4004D54F3B79AC9749982A762C75545560343BC8894171B -
Backup: A6D25AF4C396F8B1BBBDB9FE6F0CBB8EAC3CAD3D2F6A6B114DDE8B5B851B16B9

Tests: - Backup: PASS. - Python syntax: PASS. - BASE_DIR unchanged:
PASS. - Six UI sections: PASS. - Macro tab only: PASS. - Backup hash:
PASS. - Browser visual review: NOT RECORDED. - Live data integration:
NOT PERFORMED.

Known issue: - Full 12-area specification is broader than the
six-section UI shell. - Duplicate-card removal and visual acceptance are
not confirmed.

Next: - Reconfirm project files and inspect the current source without
editing. - Identify the 16 duplicate cards and provide a precise page
map. - Wait for user approval before further code edits.

[2026-11-27] SESSION 02 — MASTER README REVISION Completed: -
Consolidated the original specification and subsequent approved
requirements. - Added regional/country architecture, section-specific
functional filters, Intelligent Reports, Expand/Collapse, individual
Zoom, source freshness and approval gates. - Recorded the prior
six-section UI patch and its reported verification evidence. - Corrected
the project status so that planning, partial UI implementation, visual
approval and live integration are not confused.

Files changed: - This README replacement copy only. - No application
source code changed in this session.

Tests: - Application tests: NOT RUN; no application source was edited. -
README content review: completed as a documentation revision.

Next: - User replaces the existing README_Macro_Global_Intelligence.txt
in C:_Market_BD with this revised same-name file. - When ready to resume
implementation, inspect the current project/source without editing and
report the page map.

======================================================================
25. SESSION-END UPDATE TEMPLATE
======================================================================

Append a new entry using this structure after each future work session:

[YYYY-MM-DD] SESSION NN — TITLE Status: - …

Work attempted: - …

Work completed: - …

Files changed: - …

Backup: - …

Data sources/APIs tested: - …

Tests and exact results: - Python: - JavaScript: - BASE_DIR/path: -
Scope: - API/schema: - UI/browser: - Data integrity: - Other:

Screens/sections verified: - …

Known issues/blockers: - …

Not completed: - …

Exact next step: - …

User action required: - …

Never remove previous log entries. Record failures and unverified items
honestly.

======================================================================
END OF MASTER README
======================================================================


[2026-11-29] SESSION 03 ? PHASE 1 & 2 MACRO PAGE STRUCTURE
Completed:
- Removed the 16 duplicate regional index-card instances from the Macro page renderer only.
- Added the approved 12-area Macro Intelligence section structure.
- Retained the existing commodity and FX card renderers.
- Kept unverified data explicitly unavailable or not verified.
- No live data integration, functional filters, Expand/Collapse or Zoom controls were added.

Files changed:
- ucb_analyzer_complete.py
- README_Macro_Global_Intelligence.txt (append-only progress log)

Backup:
- C:\Capital_Market_BD\backups\ucb_analyzer_complete_Phase1_2_20261129_141015.py

Verification:
- Backup byte comparison: PASS.
- Python syntax: PASS.
- BASE_DIR invariant: PASS.
- 12 section headings: PASS.
- Overview index renderers retained: PASS.
- Commodity and FX renderers retained: PASS.
- Heatmap boundary retained: PASS.
- Existing 2-second market sync retained: PASS.
- Existing 15-second Macro sync retained: PASS.
- Browser visual review: NOT YET PERFORMED.
- JavaScript syntax test: NOT APPLICABLE ? no JavaScript was changed.
- Live data integration: NOT PERFORMED.

Next:
- User to run the dashboard and visually review the Macro page before proceeding to the next phase.


PHASE 4 - FUNCTIONAL MACRO FILTERS
Implemented Region, Country and 12-section filters. Country/Region selections are coverage targets only; verified country-level data remains unconnected. Existing sync intervals and BASE_DIR preserved.
