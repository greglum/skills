# Sources and adaptation

Reviewed December 14, 2026. This skill is original guidance. No upstream prose, code, or asset is
bundled. Read these sources only when reviewing provenance or adapting a later change; the
target project's design owner and its platform guidelines remain the authority.

## Chart choice and perception

- Financial Times, Visual Vocabulary: name the relationship before choosing a chart.
  https://github.com/Financial-Times/chart-doctor/blob/main/visual-vocabulary/README.md
- Cleveland and McGill's ranking of encodings (position, then length, angle, area, color), as
  taught in Cornell INFO 3312. https://info3312.infosci.cornell.edu/slides/04-graphical-perception.html
- Nielsen Norman Group, "Dashboards: Making Charts and Graphs Easier to Understand": length
  and position for quantities, bullet charts over gauges, no 3D.
  https://www.nngroup.com/articles/dashboards-preattentive/
- Nielsen Norman Group, "Clutter in Charts". https://www.nngroup.com/articles/clutter-charts/
- Storytelling with Data, "What clutter can we eliminate?".
  https://www.storytellingwithdata.com/blog/what-clutter-can-we-eliminate
- Bullet graph (Stephen Few's design). https://en.wikipedia.org/wiki/Bullet_graph

## Dashboards and KPI tiles

- IBM Carbon, Dashboards and Color palettes: most important top and largest; fixed categorical
  order; sequential ramps flip in dark theme.
  https://carbondesignsystem.com/data-visualization/dashboards and
  https://carbondesignsystem.com/data-visualization/color-palettes/
- Microsoft Power BI, dashboard design tips: one screen, top-left first, no mixed time frames,
  avoid 3D, pies, and gauges for comparison.
  https://learn.microsoft.com/en-gb/power-BI/create-reports/service-dashboards-design-tips
- Tableau, best practices for effective dashboards: two or three views, build at display size.
  https://help.tableau.com/current/pro/desktop/en-us/dashboards_best_practices.htm
- Tabular Editor, KPI card best practices (2026): value, comparison, gap, baseline.
  https://tabulareditor.com/blog/kpi-card-best-practices-dashboard-design
- SaaSUI, metric card patterns (2026): direction and good-or-bad separate; zero, empty, and
  error distinct. https://www.saasui.design/blog/saas-metric-kpi-card-ux-patterns

## Platforms and access

- Apple Human Interface Guidelines, Charting data and Charts.
  https://developer.apple.com/design/human-interface-guidelines/charting-data and
  https://developer.apple.com/design/human-interface-guidelines/charts
- W3C, Understanding WCAG 2.2 SC 1.4.11 Non-text Contrast.
  https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast
- Smashing Magazine, "How Accessibility Standards Can Empower Better Chart Visual Design"
  (2024): apply 3:1 to essential marks; direct labels as the second cue.
  https://www.smashingmagazine.com/2024/02/accessibility-standards-empower-better-chart-visual-design/
- Datawrapper on color and dark mode. https://www.datawrapper.de/blog/colors and
  https://www.datawrapper.de/blog/dark-mode-for-embedded-visualizations
- data.europa.eu data visualisation guide, responsive encodings.
  https://data.europa.eu/apps/data-visualisation-guide/responsiveness-changing-visual-encoding
- shadcn/ui Chart. https://ui.shadcn.com/docs/components/chart
- Apache ECharts 6 release notes. https://echarts.apache.org/handbook/en/basics/release-note/v6-feature

## AI-look tells

- MotherDuck, "Vibecoding dashboards" (2026). https://motherduck.com/blog/vibecoding-dashboards-best-practices/
- Foundey, "AI slop vs craft redesigns" (2026). https://foundey.com/blog/ai-slop-vs-craft-redesigns

## Similar skills reviewed (none bundled)

- Anthropic's `dataviz` skill bundled with Claude Code: strongest for building a new chart;
  this skill defers to it for mark-level craft.
- OpenAI `openai/plugins` data visualization skills: simplest truthful view, mobile first.
- abdiraimov-otabek/dashboard-design-skill, wshobson/agents kpi-dashboard-design, and
  d7mtg/dashboard-design (Few's mistakes) informed the KPI and layout rules.
- Gap this skill fills: a bounded pass over charts that already exist in an app, on any
  platform, inside its own library, proved with captures.

## Algorithms in scripts

- WCAG 2.2 relative luminance and contrast ratio.
- CIEDE2000 color difference (Sharma, Wu, and Dalal, 2005).
- Color vision deficiency simulation with the Machado, Oliveira, and Fernandes (2009) matrices
  at full severity, applied in linear RGB.
