# Rx Refill - design (v0.4, 24 Nov 2026)
Author: Declan Roche. Reviewers: Aoife (backend), Mihai (mobile)

## Summary
Pet owners request a repeat prescription in the Pawline app. A vet at their clinic
approves it in the staff console. The approved prescription is sent to our pharmacy
partner (VetScript Direct), who dispatch it and call us back with status.
No PII is stored by this feature beyond what the app already has.

## Components
- Mobile app (iOS/Android) -> API gateway (public, JWT from our auth service)
- rx-service (new, Node, private subnet in the VPC)
- Staff console (existing React app used by clinic staff, public URL)
- Postgres, `rx` schema
- S3 bucket `pawline-rx-pdfs` (prescription PDFs)
- VetScript Direct: we POST prescriptions to their API; they POST status webhooks to us

## Flow
1. Owner taps "Request refill" -> POST /rx/requests {pet_id, medication_id}
2. rx-service creates the request, status=pending
3. Vet opens the staff console, sees the pending list for the clinic, clicks Approve
4. rx-service renders the PDF, stores it in S3, POSTs to VetScript with the PDF link
5. VetScript calls POST /hooks/vetscript {rx_id, status}; we update status and
   push-notify the owner
6. Owner can view the prescription in the app: GET /rx/{rx_id}/pdf returns a
   pre-signed S3 URL

## Data model (rx schema)
rx_request:      id (serial), pet_id, owner_id, clinic_id, medication_id, status, created_at
rx_prescription: id (serial), request_id, vet_name, vet_registration_no, owner_name,
                 owner_address, owner_phone, pet_name, medication, dose,
                 controlled_drug (bool), pdf_key
audit_log:       id, clinic_id, action, rx_id, at

## Security notes
- All service-to-service traffic is inside the VPC, so internal calls are not
  authenticated.
- /hooks/vetscript is exposed through the public ALB (VetScript can't reach into the
  VPC). Signature verification on webhooks: TBD, phase 2. The path is documented in
  VetScript's integration guide.
- GET /rx/{rx_id}/pdf requires a valid owner JWT.[^1]
- Pre-signed URLs are valid for 7 days so owners can re-open from the push
  notification. The same link goes in the SMS fallback when push is disabled.
- Staff console: one shared login per clinic (existing behaviour, 12 logins in total).
  The Approve action is written to audit_log.
- Controlled drugs (e.g. phenobarbital) can be refilled through the same flow; the
  approving vet is expected to check.
- Secrets: VetScript API key is an rx-service env var, set by the deploy pipeline.

## Out of scope
Payments (handled by VetScript). Changes to the auth service.

## Rollout
Two pilot clinics (Kilkenny, Athlone) in January, all 12 by March.

[^1] Ownership check (JWT owner_id == rx_request.owner_id) is not in v1. Aoife: "ids
aren't guessable in practice, we'll add it with the family-sharing work in Q2".
