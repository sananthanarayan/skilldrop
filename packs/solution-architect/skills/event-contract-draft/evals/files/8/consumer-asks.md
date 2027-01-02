# What each department asked for (collected by Ciarán, 18-24 Nov)

## Bed Management (Sinéad Ó Riain)

- Admit, transfer, discharge, and cancelled admissions.
- "We must process a patient's events in the order they happened. Last year the CSV had a transfer before the admission and the board showed a patient in two beds."
- They plan to run 3 instances of their consumer for resilience.

## Pharmacy (Declan Ferriter)

- Admissions and discharges only. Not interested in bed moves.
- Needs the admitting consultant.
- Wants the planned discharge date if the PAS has it.

## Catering (Bríd Kavanagh)

- Ward and bed for each patient, and to know when they've gone.
- "Please include the diagnosis so we can plan the right meals (diabetic, renal, soft diet etc)."
- Does not need names; trays are labelled by bed.

## Laboratory (via the vendor contact)

- No changes possible before their upgrade. They key on patientId, which in the current message is the patient's PPS number (the old adapter was built that way in 2014).
- They need the current UPDATE_PATIENT message to keep arriving unchanged until then.
