# Manage plan -> Pause / Cancel (iOS + Android)
v0.3 - placeholder strings by Dev (engineer, not a writer). Please replace.

Limits: buttons 18 characters max (they truncate with "..." on small Androids).
Titles 32. Body 110. Toast 60. Row hints 40.

## Screen 1 - Manage plan
Title: "Your Subscription"
Row 1: "Skip a week"          hint: "Skip next weeks box"
Row 2: "Freeze deliveries"    hint: (none yet)
Row 3: "Cancel plan"          hint: (none yet)

## Screen 2 - Pause (reached from Row 2)
Title: "Put your account on hold"
Body: "Choose how long to pause your kit. You can pause up to 6 weeks."
Picker: 1 to 6 weeks
Button primary: "Confirm hold"
Button secondary: "Back"
Success toast: "Deliverys frozen until {date}"
Error PAUSE_LIMIT_EXCEEDED: "Error: PAUSE_LIMIT_EXCEEDED"
Error SUB_STATE_CONFLICT: "Something went wrong (SUB_STATE_CONFLICT)"
   ^ backend added this code last sprint. I don't know when it fires, need to ask Hafsa.
Error offline: "Network error"

## Screen 3 - Cancel, step 1 (reason)
Title: "We're sorry to see you go!"
Body: "Why are you cancelling your order?"
Options: Too expensive / Too much food / Going away / Didn't like the recipes / Other
Button primary: "Continue"
Button secondary: "Keep my delicious meals"      (Mireille's wording)

## Screen 4 - Cancel, step 2 (confirm)
Title: "Are you sure?"
Body: "Cancel anytime - you won't be charged again. Changes made before Tuesday midnight apply to next week's box."
Button primary: "Yes, cancel my subscription"
Button secondary: "No thanks, I don't like saving money"      (Mireille's wording)

## Screen 5 - Cancelled
Title: "Subscription cancelled"
Body: "Your plan has been cancelled."
Button: "Done"

## Deliveries tab after cancelling
Empty state: nothing yet, it's a blank screen. Needs a title, a line of body and a button.
