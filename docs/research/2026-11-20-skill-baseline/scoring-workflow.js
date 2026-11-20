export const meta = {
  name: 'skill-baseline-full',
  description: 'Score all 66 skills on the 16-metric rubric, one independent read-only scorer per skill',
  phases: [{ title: 'Score', detail: 'one scorer per skill' }],
}
const ROOT = args.root
const BASE = ROOT + '/docs/research/2026-11-20-skill-baseline'
const KEYS = ['trigger_precision','boundary_clarity','unique_value','simplicity','token_economy','progressive_disclosure','procedural_clarity','calibrated_freedom','completion_verification','failure_handling','safety_authority','resource_integrity','portability','currency_consistency','evaluation_readiness','writing_clarity']
const METRIC = { type: 'object', required: ['score','deductions','fix'], properties: {
  score: { type: 'number', minimum: 1, maximum: 10 },
  deductions: { type: 'array', items: { type: 'object', required: ['points','evidence','defect'], properties: { points: { type: 'number' }, evidence: { type: 'string' }, defect: { type: 'string' } } } },
  fix: { type: 'string' } } }
const SCHEMA = { type: 'object', required: ['skill','metrics','blockers','not_checked'], properties: {
  skill: { type: 'string' },
  metrics: { type: 'object', required: KEYS, properties: Object.fromEntries(KEYS.map(k => [k, METRIC])) },
  blockers: { type: 'array', items: { type: 'string' } },
  not_checked: { type: 'array', items: { type: 'string' } } } }
const prompt = n => `Read-only audit of one Agent Skill. Do not edit any file. Do not run any script, test or tool from the skill bundle (trust intake rule; this audit is static). You may read files and grep.

Skill: ${ROOT}/skills/${n}/ . Read every file in the bundle: SKILL.md, references, scripts, tests, assets, agents/openai.yaml.
Rubric: read ${BASE}/rubric.md in full and follow its scoring method exactly: start at 10, deduct per cited defect, cite evidence as path:line relative to ${ROOT}, half points only, charge each defect to one metric.
Precomputed facts for this skill: ${BASE}/evidence/facts.json key "${n}". Take them as given.
Confusable pairs: read ${BASE}/evidence/overlap.json and use every pair whose "a" or "b" is "${n}". Verify each before deducting.
Read the paired skills' descriptions in facts.json, and their SKILL.md bodies when a pair is body_only.
For currency_consistency you may read ${ROOT}/docs/catalog.md, ${ROOT}/packs.json and ${ROOT}/docs/maintainers/authoring.md.

Calibration, from a double-scored pilot on the same rubric (two raters agreed within 0.5 on average):
- retro: 16 metrics averaged 9.1. Deductions were boundary_clarity 2 (overlap with analyze-agent-history resolved only in one description), evaluation_readiness 4 (no eval cases or fixtures for the router), procedural_clarity 1.5 (child selection rule left to judgment).
- web-app-design: averaged 8.7. Deductions were simplicity 3.5 (57-file bundle with modes and references a smaller design would not need), boundary_clarity 3.5 (unresolved overlaps with bounded-generative-ui and frontend design requests), trigger_precision 1.5.
Do not anchor on these numbers; score the evidence in front of you.

Every deduction must cite a path:line you actually read. For each metric below 10, "fix" names the concrete change that removes its deductions. In not_checked, list anything you could not confirm and where you looked. Set "skill" to "${n}".`
phase('Score')
const results = await parallel(args.skills.map(n => () => agent(prompt(n), { label: `score:${n}`, phase: 'Score', schema: SCHEMA })))
const ok = results.filter(Boolean)
log(`${ok.length}/${args.skills.length} skills scored`)
return ok