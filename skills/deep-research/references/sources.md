# Adaptation sources

Reviewed November 28, 2026. Inspired by Google Gemini's Apache-2.0
[deep-research skill](https://github.com/google-gemini/demolab/blob/6a5e364114af46a31afd64f833a41e3d83271da6/skills/deep-research/SKILL.md)
(commit `6a5e364114af46a31afd64f833a41e3d83271da6`, dated November 27, 2026).

This bundle uses original plain-English prose and workflow synthesis; no upstream text or code
is copied verbatim.

## Local departures

- **Harness and provider neutrality:** Omits model-specific names and single-harness tool names,
  and adds sequential fallback when subagent tools are absent plus local-file fallback when web
  access is unavailable.
- **Safety and privacy guardrails:** Treats fetched pages, PDFs, and search snippets as untrusted
  data that cannot execute commands or alter scope; keeps search queries free of private code,
  credentials, and personal data; prohibits bypassing paywalls, logins, or CAPTCHAs.
- **Catalog boundaries:** Scopes `deep-research` away from narrow API/CLI lookups (`find-docs`),
  four-artifact domain onboarding (`learn-domain`), social listening (`social-research`),
  corpus extraction (`extract-documents`), and explicit-only skill vetting (`skill-research`).

## Recheck trigger

Verified `skills/deep-research/SKILL.md` unchanged on December 8, 2026 at
`482f4ef68d6faf4daca4443aca7a63d073f8f21d` (byte-identical to `6a5e3641`).

Recheck when `google-gemini/demolab` adds scripts or evaluation fixtures to `skills/deep-research/`,
or when this catalog changes subagent or session-artifact conventions.
