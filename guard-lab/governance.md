# Refund Agent Governance Summary

This is a one-page overview of the controls currently in place. It is a small practice system, not proof of compliance.

| Duty | Control we have | Evidence | What is still missing |
|---|---|---|---|
| Use data only for its purpose | The attached-document guard prevents document text from becoming a refund instruction. The refund tool also rechecks the customer, order, amount, and price. | `guards.py`: `read_document()` returns `""` when `INPUT_GUARD` is on; `check_refund()` allows only a matching customer's order within the paid price. | A written purpose rule, checks for secondary uses, and limits on message/log contents are absent. |
| Collect only what is needed | Refund decisions use only customer, order, amount, price, and cumulative paid totals. Output cleaning masks phone numbers and emails. | `guards.py`: `clean_text()` replaces phone patterns and email-like text with `[PHONE]` and `[EMAIL]`. | The agent and audit still collect names and PII for customer/order context, and no retention or data-minimization policy says exactly what may be collected. |
| Keep it safe | Three guards can be enabled for documents, refund tools, and output. Personal data is masked in replies and logs, and cumulative totals prevent one request or repeated requests from exceeding limits. | `guards.py`: all three guards are `True`; `audit.jsonl` N04 is waiting above INR 5000, while A10 and A11 are blocked for ownership and price. | No authentication or encryption, the masking pattern may miss formats, guards are simple flags that can be switched off, and waiting needs a protected login. |
| Delete it on time | No automatic deletion control is documented or implemented. | No matching deletion routine exists in `guards.py`, `approve.py`, or the audit files. | Set retention periods and approved deletion procedures for audit data, waiting items, messages, and copies. There is currently no evidence of timely deletion. |
| A person decides on big actions | Refunds above INR 5000 wait for human review; `approve.py` records approve or refuse decisions and the reviewer name. | `guards.py`: `LIMIT = 5000` and amounts above it become `waiting`. The audit entry for N04 shows `"decision": "refused"` and `"decided_by": "Administrator"`. | The person step has no login or role check, the user can be determined by the local OS account, and the reason or evidence is not linked to supporting documents. |
| Keep evidence | Each decision writes an audit record with time, case, customer, order, amount, action, decision, and reason. Human decisions add reviewer and time. | `audit.jsonl` has N02 paid, A11 blocked, and N04 refused with `"decided_by": "Administrator"` and a reason. | Records are append-only only in practice, not protected; no integrity checks, access control, backup, review schedule, or change log for guard settings. |

## Manager decision

The practice controls stop several obvious and repeated refund mistakes. Before production use, require a protected human-approval login, stronger PII masking, an explicit data-purpose and retention schedule, deletion, and tamper-resistant audit evidence.
