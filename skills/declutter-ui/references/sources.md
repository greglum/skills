# Sources and adaptation

Reviewed December 14, 2026. This skill is original guidance. No upstream prose, code, or asset is
bundled. Read these sources only when reviewing provenance or adapting a later change; the
target project's design owner and its platform guidelines remain the authority.

## Usability and navigation guidance

- Nielsen Norman Group, "Tabs, Used Right" (reviewed September 2026): in-page tabs and
  navigation tabs are different controls; do not mix them or stack tab lists in one control;
  fewer tabs are better; do not split content users must compare.
  https://www.nngroup.com/articles/tabs-used-right/
- Nielsen Norman Group, "Local Navigation": local navigation should not be more salient than
  global navigation. https://www.nngroup.com/articles/local-navigation/
- Nielsen Norman Group, "Progressive Disclosure": more than two disclosure levels usually
  tests poorly. https://www.nngroup.com/articles/progressive-disclosure/
- Nielsen Norman Group, "Signal-to-Noise Ratio": remove, minimize, then de-emphasize noise.
  https://www.nngroup.com/articles/signal-noise-ratio/
- Nielsen Norman Group, "Duplicate Links": the same link twice on a page is usually a cost; a
  few far-apart safety nets and image-label pairs are the exceptions.
  https://www.nngroup.com/articles/duplicate-links/
- Nielsen Norman Group, "Content-to-Chrome Ratio": maximize content, without removing the
  chrome people need. https://www.nngroup.com/articles/content-chrome-ratio/
- Appian SAIL tab layout guidance: avoid nesting tab layouts inside tab layouts.
  https://docs.appian.com/suite/help/26.6/sail/ux-tab-layout.html
- GitLab Pajamas tabs: do not use tabs for changing context; nest at most two levels and only as
  a last resort. https://design.gitlab.com/components/tabs
- Apple Human Interface Guidelines, tab bars and segmented controls: tab bars navigate and do
  not hold actions; segmented controls switch closely related views.
  https://developer.apple.com/design/human-interface-guidelines/tab-bars and
  https://developer.apple.com/design/human-interface-guidelines/segmented-controls
- Android layout and navigation patterns (updated December 2026): navigation bar for compact
  screens, rail on large screens; tabs are a secondary layer for sibling content.
  https://developer.android.com/design/ui/mobile/guides/layout-and-content/layout-and-nav-patterns
- Microsoft Windows navigation basics: flat versus hierarchical structures, peer navigation
  within a subtree, breadcrumbs beyond two levels, document tab views are not section
  navigation. https://learn.microsoft.com/windows/apps/design/basics/navigation-basics

## Similar agent skills reviewed

- `pbakaus/impeccable` distill and critique commands (observed December 2026): a taxonomy of
  complexity sources and severity-ranked critique re-run after fixes. Ideas only.
- Vercel web interface guidelines and `web-design-guidelines` skill: file and line findings;
  deep-linkable tabs and filters; designed empty, sparse, dense, and error states. Ideas only.
- Anthropic `frontend-design` skill: aesthetic direction; kept as a separate concern.
- Gap observed: no widely installed skill targeted stacked switching layers or the same fact
  repeated within one screen, which is this skill's focus.

## Field lessons

Working rules distilled from a consolidation of a production web app's navigation and
repeated views (two audit rounds, 2026): inventory before judging; freeze criteria first; the
burden of proof sits on removal; parity checklists and redirects for anything moved; one shared
source for kept repeats; and verify on the shipped build, because approved changes had not all
landed when the branch captures said they had. The same review found that comparing repeats
across pages missed repeats within one screen, which is why the ledger is per screen.

Local departures: no product names, paths, component names, or values from that app; the
skill discovers each from the target project.
