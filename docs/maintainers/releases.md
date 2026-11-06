# Public release ledger

Record one row per verified public snapshot, newest first. Keep this ledger private.
Use full source and public commit IDs and link the PR and required checks. Record an empty
preview only after `sync_public.py` compares that exact private source with a clean checkout
of that public head and reports no changed or removed paths. The ledger records delivery;
it does not authorize publication or replace the release checks.

| Public head | Public PR | Private source | Required checks | Preview result and evidence | Recorded |
| --- | --- | --- | --- | --- | --- |
| `a92d75c57adf5db4e7606db1d8da8da4ea92cc23` | [agent-toolkit#13](https://github.com/greglum/agent-toolkit/pull/13) | Source `42aec83b37286881112924ee85cb47ef2ada5d45`, [skills#76](https://github.com/greglum/skills/pull/76) | [Check run 42143651055](https://github.com/greglum/agent-toolkit/actions/runs/42143651055): success | `sync_public.py 42aec83` against a clean checkout of this head: 0 changed, 0 removed, 360 files | 2026-11-05 |
| `95e68d1fbc2d663f79af9f9d97360ab17188d6f2` | [agent-toolkit#12](https://github.com/greglum/agent-toolkit/pull/12) | Source `cffb83a85195934c7ed7888aad2af656ab6884ce`, [skills#74](https://github.com/greglum/skills/pull/74) | [Check run 41960265219](https://github.com/greglum/agent-toolkit/actions/runs/41960265219): success | `sync_public.py cffb83a` against a clean checkout of this head: 0 changed, 0 removed, 360 files | 2026-11-05 |
| `9ceee4665f76687ced534f9315df92fd8f12290e` | [agent-toolkit#11](https://github.com/greglum/agent-toolkit/pull/11) | Source `73ef705aa1f8dc5817b58b757be186bb87fc85b3`, [skills#73](https://github.com/greglum/skills/pull/73) | Check succeeded on the merge commit, [run](https://github.com/greglum/agent-toolkit/actions/runs/41953127180) | `sync_public.py 73ef705 <clean clone of 9ceee46>` reported 0 changed, 0 removed, 360 files | 2026-11-04 |
| `ef7613cab8f912ea09dd737ef654d844088c56ef` | [agent-toolkit#10](https://github.com/greglum/agent-toolkit/pull/10) | Source `f511a82e13397e38c1d1d27701c7b8d1bbf147c5`, [skills#69](https://github.com/greglum/skills/pull/69); content equivalence confirmed by the preview | Both reported Check runs succeeded on PR head `993fd75f1ad128a35b7b11ee24db0b47cdf11fd0`; [run 1](https://github.com/greglum/agent-toolkit/actions/runs/41933774410), [run 2](https://github.com/greglum/agent-toolkit/actions/runs/41933753530) | `sync_public.py f511a82 <clean clone of ef7613c>` reported 0 changed, 0 removed, 354 files, on 2026-11-04, independently of the donor report; the receipt is in the portfolio readiness record | 2026-11-04 |
