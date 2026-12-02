# Production dashboard - current state (exported 27 Nov 2026)

## Tiles (views in the last 90 days, from the BI tool's usage log)

| #  | Tile                                        | Views (90d) |
|----|---------------------------------------------|-------------|
| 1  | OEE by machine (today)                      | 212 |
| 2  | Plant OEE - month to date                   | 198 |
| 3  | Unplanned downtime by machine (last 24h)    | 240 |
| 4  | Downtime reasons Pareto (last 7 days)       | 61 |
| 5  | Scrap rate by machine (yesterday)           | 187 |
| 6  | Scrap kg by shift                           | 44 |
| 7  | Orders due in next 5 days vs produced       | 176 |
| 8  | Overtime hours - month to date              | 90 |
| 9  | Mould changeovers today                     | 73 |
| 10 | Cycle time vs standard by machine           | 58 |
| 11 | Energy kWh per kg                           | 12 |
| 12 | Total parts produced since 2019             | 9 |
| 13 | LinkedIn followers                          | 3 |
| 14 | Website visits                              | 2 |
| 15 | Headcount by shift                          | 31 |
| 16 | Absenteeism %                               | 37 |
| 17 | Safety: days since last lost-time injury    | 205 |
| 18 | Customer complaints open                    | 66 |
| 19 | Raw material stock (days of cover)          | 84 |
| 20 | Maintenance work orders open / overdue      | 151 |
| 21 | Top 10 customers by revenue (YTD)           | 7 |
| 22 | Weather                                     | 1 |

Tile 12 currently reads 48.2M. The MD likes it for customer visits.

## Where the data comes from

- MES (machine monitoring): machine status, downtime events, cycle counts. Updates every 5 minutes.
- ERP: orders, due dates, stock, overtime. Nightly batch, finishes about 02:00.
- Scrap: weighed and written on the shift sheet, then captured into the scrap spreadsheet by the quality clerk. She uploads the previous day's sheets at about 10:00 each morning.
- Maintenance system: work orders. Syncs hourly.
- HR: headcount, absenteeism. Weekly, on Mondays.

## Notes from the last ops review

- OEE: the MES tile shows 71% month to date. Finance's monthly pack says 64% for the same period. Pieter (finance) says theirs counts planned downtime (changeovers, planned maintenance) as available time and the MES leaves it out. Nobody has decided which one is "the" OEE.
- Shift managers say tile 5 is "always old news".
- Scrap rate target: was going to be set at the October ops review. It wasn't.
