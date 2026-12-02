# Lab induction: first week

_Owner: Lab Operations. Last reviewed 2026-11-18._

> [!WARNING]
> Do not enter Lab 3 (BSL-2) until you have completed step 4 below and Henrik has signed your card.

> [!NOTE]
> Lab coats are collected for laundering every Thursday before 10:00.

## Before your first day

- [x] Send your vaccination record to occupational health
- [x] Complete the online chemical safety module
- [ ] Collect your access card from reception
- [ ] Book the BSL-2 walkthrough with Henrik
- [ ] Read the spill procedure ([spill-procedure.md](./spill-procedure.md))
- [ ] Label your freezer box (see naming below)

## Where things are

![Eyewash stations and exits, ground floor](img/eyewash-map.png)

| Room | Use | Access | Notes |
|------|-----|--------|-------|
| Lab 1 | General wet lab | All staff | Ethanol <70% & IPA kept in the yellow cabinet |
| Lab 2 | Cell culture | Trained users | Book hoods in the calendar |
| Lab 3 | BSL-2 | Signed card only | No phones |
| Cold room | 4 C storage | All staff | Door alarm after 90 s |
| Freezer farm | -80 C | All staff | Gloves required; log every box |

## Freezer box naming

Use the script on the shared drive to print a label:

```bash
./print-label.sh --owner "$USER" --project NB-2291 --box 3 && echo "printed <ok>"
```

Format: `INITIALS_PROJECT_BOXNO`, for example `MKJ_NB-2291_03`.

## Induction flow

```mermaid
flowchart LR
  A[HR paperwork] --> B[Safety module]
  B --> C[Walkthrough]
  C --> D[Card signed]
```

<details>
<summary>What if Henrik is away?</summary>

Ask Sanne (deputy biosafety officer). Walkthroughs are not delegated further.[^1]

</details>

## Contacts

1. Biosafety officer: Henrik Aagaard, henrik.aagaard@nordlys.example.com
2. Deputy: Sanne Lykke, sanne.lykke@nordlys.example.com
3. Facilities desk: ext. 4410

[^1]: Rule BS-12, revised March 2026.
