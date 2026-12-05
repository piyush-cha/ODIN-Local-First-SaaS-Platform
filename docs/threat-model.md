# ODIN Threat Model & Security Controls

| Threat | Mitigation Implemented |
|---|---|
| **Prompt Injection in Uploaded Contracts** | All retrieved/ingested contract text is wrapped in `<untrusted_contract_excerpt>` XML tags with HTML escaping (`qa_service.py`, `agents/base.py`). System prompts explicitly treat excerpt content as passive data only. |
| **Hallucinated Citations / Fabricated Clauses** | `qa_service.py` and `thor.py`/`loki.py`/`heimdall.py` validate every returned `chunk_id` against the actual retrieved/ingested database chunk IDs and strip any fabricated references. Empty retrieval returns an explicit refusal. |
| **Cross-Tenant Data Leakage** | JWT carries `sub`, `org_id`, and `role`. `get_current_tenant` verifies active DB membership; all repository queries filter by `organization_id`. Verified by `test_contracts_api.py`. |
| **Malicious File Upload / Path Traversal** | `validator.py` enforces extension allowlist (`.pdf`, `.docx`, `.txt`), 25 MB limit, and PDF/DOCX magic-byte checks. `LocalStorageBackend` sanitizes filenames and blocks `..` traversal outside `storage/`. |
| **Unauthorized Autonomous Actions** | Agents have no email, payment, or contract-mutation tools. High/Critical findings trigger `Approval` records requiring explicit human `approved` / `rejected` decisions logged to `audit_logs`. |

> **Legal Disclaimer:** ODIN provides AI-assisted decision support only and does not constitute or replace qualified legal advice.
