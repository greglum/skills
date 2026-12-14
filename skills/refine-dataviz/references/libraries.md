# Libraries

Keep the chart library the app already uses. This table is for finding its accessibility and
theming hooks, and for the rare case where the app has none. Versions were checked on
December 14, 2026; confirm current versions and licenses before adding anything.

| Platform | Default when none exists | Theming hook | Accessibility hook | Notes |
| --- | --- | --- | --- | --- |
| React with Tailwind or shadcn/ui | shadcn/ui chart (Recharts 3) | `ChartConfig` with `--chart-1` to `--chart-n` variables per theme | `accessibilityLayer` prop | Recharts 3.11 at review time |
| Other web | Apache ECharts 6, or Observable Plot for simple static charts | ECharts token themes and runtime theme switch; Plot via CSS and options | ECharts `aria` option with decal patterns; Plot `ariaLabel` and `ariaDescription` | Vega-Lite 6 suits generated specs |
| Apple (iOS, iPadOS, macOS) | Swift Charts | Asset catalog colors, `foregroundStyle` | Audio Graphs and per-mark `accessibilityLabel` and `accessibilityValue` | Avoid the 3D chart types for dashboards |
| Android (Compose) | Vico | Theme-driven line and column specs | Content descriptions on the chart host | MPAndroidChart is Views-era and little maintained; keep only if present |
| Flutter | fl_chart | Theme extension colors | `Semantics` wrappers with summaries | Syncfusion charts are commercial |
| Desktop web shells (Electron, Tauri) | Same as web | Same as web | Same as web | |
| Windows (WinUI, WPF) | Whatever the app ships | Resource dictionaries | Automation peers | Not researched in depth |

Licenses to check before adding: Highcharts is proprietary for commercial use; ApexCharts 8 on
npm points to a license file rather than MIT; AG Charts Enterprise is commercial. Nivo had no
release for about eighteen months at review time; Tremor's npm package is stale, though its
copy-paste blocks are MIT.

Prefer declarative grammars and existing wrappers over hand-written D3, and SVG over Canvas
unless the point count or frame budget needs Canvas.
