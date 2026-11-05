# Public release ledger

Record one row per verified public snapshot, newest first. Keep this ledger private.
Use full source and public commit IDs and link the PR and required checks. Record an empty
preview only after `sync_public.py` compares that exact private source with a clean checkout
of that public head and reports no changed or removed paths. The ledger records delivery;
it does not authorize publication or replace the release checks.

| Public head | Public PR | Private source | Required checks | Preview result and evidence | Recorded |
| --- | --- | --- | --- | --- | --- |
| `ef7613cab8f912ea09dd737ef654d844088c56ef` | [agent-toolkit#10](https://github.com/greglum/agent-toolkit/pull/10) | Source `f511a82e13397e38c1d1d27701c7b8d1bbf147c5`, [skills#69](https://github.com/greglum/skills/pull/69); content equivalence confirmed by the preview | Both reported Check runs succeeded on PR head `993fd75f1ad128a35b7b11ee24db0b47cdf11fd0`; [run 1](https://github.com/greglum/agent-toolkit/actions/runs/41933774410), [run 2](https://github.com/greglum/agent-toolkit/actions/runs/41933753530) | `sync_public.py f511a82 <clean clone of ef7613c>` reported 0 changed, 0 removed, 354 files, on 2026-11-04, independently of the donor report; the receipt is in the portfolio readiness record | 2026-11-04 |
