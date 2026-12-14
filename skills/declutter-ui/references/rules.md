# Declutter rules

Rules are written for any platform. The project's design system and the platform's own
guidelines decide the specific control; these rules decide how many layers there are and what
each one is for. Cite the rule ID in every finding. Provenance is in [sources.md](sources.md).

## Contents

- [Navigation (N)](#navigation-n)
- [Choosing a control](#choosing-a-control)
- [Redundancy (R)](#redundancy-r)
- [Chrome (C)](#chrome-c)
- [Hierarchy (H)](#hierarchy-h)
- [Platform mapping](#platform-mapping)
- [Acceptance bar](#acceptance-bar)

## Navigation (N)

| ID | Rule | Common failure | Usual fix |
| --- | --- | --- | --- |
| N1 | One owner per level: one control moves between destinations, one switches views inside a screen. | Tabs that change pages sit above tabs that change panels, styled alike. | Destinations in the global control (sidebar, tab bar, rail, menu); one in-screen switcher below. |
| N2 | At most two visible switching layers on a screen (destination plus one view switcher). | A third switcher (view, then sub-view, then mode) in the same toolbar. | Turn the third layer into a filter, a menu, a section with a heading, or its own destination. |
| N3 | No tabs inside tabs. | A tab panel that contains another tab strip. | Sections with headings on one page, list and detail, or a separate destination. |
| N4 | A control that navigates looks and behaves like navigation; a control that switches a panel keeps the user in place. | Panel tabs that change the URL and header, or nav links styled as segmented buttons. | Match the control to what it does; keep the header and breadcrumb fixed while panels switch. |
| N5 | A record or detail screen replaces the section switcher with a way back (breadcrumb, back button), not a second strip. | Section tabs stay visible above a record's own tabs. | Hide section-level switching on detail screens and show the path back. |
| N6 | Local navigation is never louder than global navigation. | In-page pills heavier than the sidebar. | Lower the weight of the inner control. |
| N7 | A strip with one option is not shown; a strip of many options means the grouping is wrong. | One lonely tab, or ten tabs that scroll. | Hide single-option strips; regroup long ones into an index or sidebar group. |
| N8 | A view a user can switch to can be linked to and restored (on the web, in the URL; natively, in restored state). | Refresh or back loses the chosen view. | Persist the selection where the platform keeps state. |
| N9 | Keep hierarchy shallow: beyond two levels, show the path (breadcrumb, title with parent). | Users cannot tell where they are three levels down. | Flatten, or show the path. |

## Choosing a control

Pick by how the pieces of content relate, not by habit.

| Relationship | Control |
| --- | --- |
| Different audience, task, or entity | Its own destination in global navigation |
| Distinct content at the same level, rarely compared | In-screen tabs |
| The same data in another form (table, chart, board) or slice | One compact view switcher (segmented control) |
| Subsets of the same data by attribute | Filters |
| Grouping or ordering | A view or sort menu |
| Content users must compare side by side | Keep it on one screen; do not split it |
| Rare or advanced options | Progressive disclosure behind one clearly labeled control |

Nesting order when layers are justified: destination, then tabs, then view switcher, then
filters. A layer that skips this order is a finding.

## Redundancy (R)

| ID | Rule | Common failure | Usual fix |
| --- | --- | --- | --- |
| R1 | Each fact appears once per screen unless a repeat has a stated user reason. | A KPI strip and the chart headline below it state the same count; a header badge and a table footer both show the total. | Keep the instance where the user decides; drop or link the others. |
| R2 | Each action appears once per region. | The same Export or Ask action in a toolbar, a header, and an empty state at once. | One placement per region; the empty state may offer it only when nothing else is visible. |
| R3 | Same name means same number, and the same number keeps the same name. | Two "Active" counts that disagree; one metric called three things. | Qualify look-alikes with entity, scope, and period; drive kept repeats from one definition and query. |
| R4 | One label names one thing. | "Timeline" for three different views; a view named like its parent section. | Rename by what the view shows; do not repeat the parent's label. |
| R5 | A label the surrounding chrome already shows is not repeated. | Page title that repeats the active tab and the sidebar item. | Drop the visible repeat (keep it for assistive tech when the platform needs it). |
| R6 | A repeated link or action is acceptable only as a far-apart safety net on a long screen, or as an image paired with its label. | The same link three times to fill space. | Remove the space fillers. |
| R7 | Repeated decoration per item adds no information. | A "Category:" label on every card, the same icon for two different things. | State the shared fact once as a group heading; give different things different icons. |

Before any Consolidate or Remove verdict, record for each instance: where it is, who sees it,
what it shows, its data source, the job it serves, and where it leads. Repetition alone is not a
defect; repetition without a user reason is.

## Chrome (C)

| ID | Rule | Common failure | Usual fix |
| --- | --- | --- | --- |
| C1 | Title, view switcher, count, and the one primary action share one header band where they fit. | Four or more stacked bands (banner, title row, tab row, toolbar, filter row) before the first data. | Merge bands; move rare controls into a menu. |
| C2 | One primary action per region. | Two filled buttons competing in a header or dialog footer. | One primary; the rest secondary or in a menu. |
| C3 | Borders, shadows, backgrounds, and badges carry meaning or go. | Card inside card inside panel, each with its own border. | Flatten containers; use spacing and headings to group. |
| C4 | Persistent banners earn their space. | A full-width announcement on every visit. | Dismissible, scoped to the screen it is about, or gone. |
| C5 | Badges and color mark exceptions, not every item. | Status color on every row, so nothing stands out. | Color only the states that need attention. |
| C6 | Empty, loading, and error states say what happened and what to do next, once. | An empty state that repeats the header's actions and explanation. | One message and at most one action. |

## Hierarchy (H)

| ID | Rule | Common failure | Usual fix |
| --- | --- | --- | --- |
| H1 | The primary job of the screen is visible first without scrolling at the main form factor. | Summary chrome pushes the working content below the fold. | Reorder; collapse summaries the user rarely reads. |
| H2 | Visual weight follows task importance. | Secondary metrics louder than the main list. | Reduce weight of supporting content. |
| H3 | The screen still reads in grayscale. | Hierarchy carried only by color. | Fix size, weight, and spacing before color. |
| H4 | Same job, same control, same weight across screens. | Large pill tabs on one screen and a compact switcher on another for the same kind of choice. | Use one component and size for the job everywhere. |

## Platform mapping

Use the platform's own control for each layer; the layers themselves do not change.

| Platform | Destinations | In-screen view switch | Avoid |
| --- | --- | --- | --- |
| Web app | Sidebar or top navigation; breadcrumb on detail screens | One tab strip or segmented control in the page header | Tab rows under tab rows; panel tabs that act like links |
| iOS and iPadOS | Tab bar (sidebar-adaptable on iPad) | Segmented control in the navigation bar or content | Top tab strips under a tab bar; actions in the tab bar |
| macOS | Sidebar or window-level navigation; menu bar for commands | Segmented control in the toolbar; tab view in the main area | Tabs inside tab views; toolbar crowded with modes |
| Android | Navigation bar (compact), navigation rail or drawer (large screens) | Tabs or segmented buttons under the top app bar | Tabs at the bottom; a second tab row; the same bar at every size |
| Windows | Navigation view (left for many sections, top for few) | Selector bar, pivot, or segmented control in content | Document tab views used as section navigation |
| Cross-platform frameworks | Map to the host platform's destination control | One switcher per screen | Copying one platform's layout to every form factor unchanged |

## Acceptance bar

- Every screen shows at most two switching layers, and no tab strip sits inside another.
- Every repeated fact, action, or label on a screen has a recorded Keep reason or is gone.
- Same-name values agree, and kept repeats share one source.
- The header region holds one band where content fits, with one primary action.
- The parity checklist passes on the render: nothing the user could reach or do before is lost,
  and retired links resolve.
- The project's checks and accessibility checks pass on every changed control.
