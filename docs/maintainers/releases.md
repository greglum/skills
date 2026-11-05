# Public release ledger

Record one row per verified public snapshot, newest first. Keep this ledger private.
Use full source and public commit IDs and link the PR and required checks. Record an empty
preview only after `sync_public.py` compares that exact private source with a clean checkout
of that public head and reports no changed or removed paths. The ledger records delivery;
it does not authorize publication or replace the release checks.

| Public head | Public PR | Private source | Required checks | Preview result and evidence | Recorded |
| --- | --- | --- | --- | --- | --- |
| `ef7613cab8f912ea09dd737ef654d844088c56ef` | [agent-toolkit#10](https://github.com/greglum/agent-toolkit/pull/10) | Donor-reported source `f511a82e13397e38c1d1d27701c7b8d1bbf147c5`, [skills#69](https://github.com/greglum/skills/pull/69); source equivalence not reverified | Both reported Check runs succeeded on PR head `993fd75f1ad128a35b7b11ee24db0b47cdf11fd0`; [run 1](https://github.com/greglum/agent-toolkit/actions/runs/41933774410), [run 2](https://github.com/greglum/agent-toolkit/actions/runs/41933753530) | NOT RECREATED: the earlier 354-file empty-preview claim has no inspected receipt | 2026-11-04 |
