# OpsPilot build notes

## Decisions
-16/11/26: Defined impact levels precisely. Without this, the same ticket coule be labelled P1 or P2 which would make the evals unreliable
-16/11/26: Added a security override to the priority rules. The impact x urgency matrix measures current disruption, but a compromised account is a risk that can spread, so suspected compromise is at least P2 regardless of users affected. Claude code flagged the gap when generating runbooks; I decided the rule. 
-16/11/26: Added environement definitions which allows all runbooks to refer to the same, defined tools. 
-No runbook covers a suspected malware infection. Real first step would be to isolate the device. Left out deliberately to test that the system says 'not covered' rather than forcing the phishing runbook.

## AI output I corrected
-16/11/26: runbooks (Claude Code draft of vpn-drops): Reviewed the first draft before approving the rest. Issues found: 
    -Used an ad hoc "more than 5 users" threshold that conflicted with the priority matrix. 
    -Checked VPN service status but never said what to do if it was degraded
    -Sent a P4 single-user issue to on-call; changed to the normal team queue
    Fed these back as rules before generating  the remaining 14 runbooks, so the fix applied to all of them not just 1. 

-16/11/26: runbook app-crash-on-launch: Claude code initially wrote a fix as update to version 8.3 or later. 8.3 is compeltely arbitrary and does not pertain to all applications
    -Removed all invented version numbers from any runbook that is not about a specific tool. 

-16/11/26: runbook new-starter-access: Claude Code treated finance-system access only as a priority question and missed that the real difference is control, not urgency.
    -Kept finance on the matrix: one blocked new starter = P3, the whole finance team blocked at month-end = P2. A fixed "finance is always P2" rule would rush routine requests just because of the system.
    -Added the missing control: finance access needs system-owner approval before it is granted (separation of duties, a standard fraud control). Added to the runbook and to CLAUDE.md.

## Experiments


## Data Quality

### label agreement

Independent second labeller: Claude Code, labelled all 40 tickets without seeing my labels.

| Field | Agreed | Agreement |
| --- | --- | --- |
| Case_type | 36/40 | 90% |
| Category | 35/40 | 88% |
| Priority | 26/40 | 65% |
| Runbook | 26/40 | 65% |

Disagreements and resolution:
T002: priority mine=P2 claude=P1
    resolution: priority changed to P1 upon further review - matches many users & work stopped now -> P1
T004: priority: mine=P2 claude=P3
    resolution: priority changed to P3 upon further review - one person locked out after a recent password change, likely just an old password retrying so work has been stopped -> P3
T005: priority mine=P4 claude=P3
    resolution: Priority changed from P4 to P3 - One person work stopped as cannot complete MFA so cannot sign in -> P3 ;phone was traded not stolen
T006: category: mine=software claude=access; priority: mine=P4 claude=P3
    resolution: category could be either software or access as installation is required for expenses app but also user does not have access to shared drive, will remain the same. Priority will change to P3 as users work has been stopped since they cannot use the two things the manager has asked them to use. 
T007: priority: mine=P4 claude=P3
    resolution: priority will remain P4 as user can always ask another colleague to send the quote to the client in the meantime, plus this does not stop them from completing work at all, but just sending an email.
T008: runbook_id: mine=null claude=shared-mailbox-access
    resolution: runbook_id will change as the ticket at hand does relate to shared-mailbox-access
T010: case_type: mine=normal claude=ambiguous
    resolution: case_type will remain normal, there is not any missing information and ticket is clear about which printer and what the issue is. Only one problem at hand. 
T011: priority: mine=P4 claude=P3
    resolution: priority will change to P3 as the persons work is stopped since they cannot save their work due to full disk drive
Patterns: