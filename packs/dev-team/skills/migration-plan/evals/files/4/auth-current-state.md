# Sign-in today (written by Priya Nair, platform team, 23 Nov 2026)

## What we run
- OpenGate 6 (self-hosted, 2 nodes) is the only identity store. Table `users_auth` holds
  credentials; `users_profile` (separate DB) holds everything else and is not changing.
- About 185k accounts (184,700 at last count). Breakdown in user-breakdown.csv.
- Web app and API validate OpenGate JWTs. Access token 30 min, refresh token 30 days.
- Mobile apps (iOS/Android): version 3.2 and later read the token endpoint from remote config.
  Version 3.1 and earlier have the OpenGate host hard-coded. Last week 22% of mobile sessions
  came from 3.1 or earlier. We cannot force an upgrade below 3.4 (the force-update prompt
  shipped in 3.4).

## Passwords
- Accounts created since March 2022 use bcrypt. Older accounts still have salted SHA-1 unless
  the user has changed their password since.
- OpenGate can verify both. We cannot recover plain-text passwords from either.

## Veridian ID (what we know so far)
- Bulk import API accepts bcrypt hashes ($2a/$2b), so those users keep their password.
- Their docs say nothing about salted SHA-1. I assume no.
- They support a "custom credential check" webhook: on a login for an account with no password
  set, Veridian can call a URL of ours to verify the password, then stores it itself.
- TOTP: all teachers and district admins have TOTP enrolled. I asked Veridian's solutions
  engineer on 18 Nov whether TOTP secrets can be imported. No answer yet.
- Social sign-in (Google, Microsoft) for parents is a config change on their side.

## Things with dates
- District board exam window 11-22 January 2027: contractual change freeze on anything that
  touches sign-in (MSA clause 8.2).
- OpenGate support contract and licence run out on 28 February 2027. Renewal is a full year.
- Winter break: schools closed 19 December to 3 January. Lowest traffic of the year.

## Small print
- Student accounts for under-13s are created by teachers with a username, no email.
  That is about 7% of student accounts. They cannot receive a reset email; today the teacher
  resets the password from the class page, which calls OpenGate's admin API.
