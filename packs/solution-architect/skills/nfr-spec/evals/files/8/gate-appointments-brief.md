# Truck gate appointment system: brief for RFP

Nordholm Port Authority, Terminal Operations
Author: Ingrid Solbakken        Draft 2, 20 Nov 2026

## What it is

Hauliers book a time slot to deliver or collect a container. At the gate a camera reads the number plate, the system checks for a valid appointment, and the barrier opens. No appointment, no entry.

## Users

- Haulier dispatchers (office, desktop): make and change bookings, often 50+ at a time.
- Truck drivers (phone, in the cab): see their slot, get the lane assignment, report a delay.
- Gate clerks (4 lanes, one clerk station): handle exceptions.
- Terminal planners: set slot capacity per hour.

## Numbers

- About 1,200 truck visits a day today, expected to reach 1,600 by 2029.
- The busiest hour carries about 14% of the day's visits.
- Peak is 300 trucks/hour.
- 4 gate lanes. A gate transaction (plate read to barrier up) should take 45 seconds or less.
- Around 180 haulier companies, roughly 2,500 registered drivers.

## Requirements we already know

- Availability: 99.99%.
- All personal data deleted after 90 days (GDPR).
- Must integrate with the Terminal Operating System (TOS) for container status.
- Web and mobile.

## Timeline

RFP out in January 2027. Go-live target: September 2027.

## Budget

To be set after supplier responses. No figure approved yet.

---
[a] Customs requires that gate-in and gate-out records (plate, container number, time, appointment reference) be kept for 5 years.
