# Rules

Rule IDs for findings. Each rule says what to look for and the usual fix. The project's design
owner and its platform guidelines win where they decide otherwise; record the reason.

## Q: Question and form

| ID | Look for | Usual fix |
| --- | --- | --- |
| Q1 | A chart or tile that answers no question a user of this screen asks | Remove it, or name the question in its title and keep it |
| Q2 | Form chosen for looks, not for the data's job (magnitude, change over time, ranking, part-to-whole, deviation, distribution, correlation, flow, spatial) | Pick by job: sorted bars to compare, a line for time, a stat tile for one value, a histogram or box for spread, a scatter for relation |
| Q3 | Pie or donut with more than about five slices, or slices too close to compare | Sorted bars; keep a donut only for two or three stark parts |
| Q4 | Gauge, dial, or radial progress for a value against a target | Bullet graph or a bar with a target tick |
| Q5 | 3D, perspective, or shadowed marks | Flat marks |
| Q6 | Two value axes on one chart | Two aligned charts sharing the x axis, or index both series to one scale |
| Q7 | Many lines in one plot (more than about five) | Highlight one or two against gray, or small multiples on a shared scale |
| Q8 | Too few points for the form (a trend from three points, a scatter of five) | A different grain, a table, or a tile with a comparison |
| Q9 | Same question answered twice on one screen | Keep the clearer one; see `declutter-ui` for screen-level repeats |

## K: KPI tiles

| ID | Look for | Usual fix |
| --- | --- | --- |
| K1 | More than about five to seven headline tiles, all the same size | The three to five that drive decisions lead, largest and first in reading order; the rest move lower or behind a link |
| K2 | A number with no comparison | Add a labeled comparison ("vs prior 7 days", "target 95%") and the gap |
| K3 | Delta color tied to direction, not meaning (a rise in churn shown green) | Arrow shows direction; color shows good or bad for this metric, with text or icon too |
| K4 | Excess precision or mixed units (1,234,567.89 beside 1.2M) | One formatter: about two or three significant digits, consistent units and suffixes |
| K5 | Zero, no data yet, and could not load shown the same (or as a dash) | Three distinct states with words |
| K6 | Decorative sparkline with no axis meaning or window | Keep only with a stated window, or remove |
| K7 | Invented, placeholder, or hard-coded demo numbers on a real screen | Real data or an honest empty state; label seeded demo data as such |

## C: Color

| ID | Look for | Usual fix |
| --- | --- | --- |
| C1 | Rainbow or default library palette with no meaning | One accent plus grays; color only what the question is about |
| C2 | Category colors change when a filter or sort changes | Fixed order bound to the entity, from one categorical list |
| C3 | A value ramp on unordered categories, or many hues for one measure | Categorical colors for categories; one-hue sequential ramp for amounts; two hues with a neutral middle for above and below a reference |
| C4 | Status colors (red, amber, green) reused as series colors | Reserve status colors; pair them with an icon or words |
| C5 | Gradients, glow, neon, glass, or a colored card border as decoration | Solid fills; emphasis by contrast and position |
| C6 | Dark theme made by inverting or reusing light values | Pick dark values checked against the dark surface |
| C7 | Marks under 3:1 against the surface or pairs hard to tell apart with color vision deficiency | Run `palette_check.py`; adjust, or add direct labels so color is not the only cue |

## L: Labels and chrome

| ID | Look for | Usual fix |
| --- | --- | --- |
| L1 | Title restates the chart type ("Bar chart of revenue") or is missing | Title names the question or the finding; unit, window, and source in the subtitle or footer |
| L2 | Legend far from the data when direct labels would fit | Label lines and bars directly; keep a legend only when direct labels collide |
| L3 | A value printed on every point or bar | Label the values that matter (last, max, target, outlier) |
| L4 | Heavy, dashed, or many gridlines; boxed plot areas; tick values like 0, 17, 34 | Few light solid gridlines, round ticks, no plot border |
| L5 | Bars not starting at zero, or comparable charts on different scales | Zero baseline for bars; shared scales for charts meant to be compared |
| L6 | No reference for targets, averages, or notable events | Reference line or annotation, sparingly |
| L7 | Rotated, clipped, or colliding axis labels | Fewer ticks, shorter formats, horizontal bars for long names |

## D: Dashboard layout

| ID | Look for | Usual fix |
| --- | --- | --- |
| D1 | No reading order: everything the same size and weight | Most important top-left and largest; supporting detail after |
| D2 | Mixed time windows across tiles and charts with no label | One window for the screen, stated once; exceptions labeled |
| D3 | Filters on every chart | One filter row for the screen; charts that share data respond together |
| D4 | Needs scrolling to see what the screen is for | The answer to the screen's main question above the fold |
| D5 | Card on card, borders around every chart | One surface level; group by spacing |

## S: States and motion

| ID | Look for | Usual fix |
| --- | --- | --- |
| S1 | Blank chart, frozen spinner, or broken axes when there is no data | Designed empty state with words and, where useful, the next step |
| S2 | Skeleton flash or reflow on every refetch | Skeleton on first load only; keep the previous render, dimmed, while refreshing |
| S3 | Error shown as zero or as an empty chart | Error state with words and retry |
| S4 | Stale data with no time stamp | "Updated" time near the screen title |
| S5 | Entrance animation on every chart, or motion that ignores reduced motion | One brief, purposeful transition at most; honor the reduced motion setting |

## A: Access

| ID | Look for | Usual fix |
| --- | --- | --- |
| A1 | Values readable only on hover or tap | Key values printed; hover adds detail only |
| A2 | No text alternative | A one-line summary and a table view or data export |
| A3 | Not reachable by keyboard or screen reader | The library's accessibility layer (see libraries) and focusable marks or a table |
| A4 | Tiny hit targets on marks or legends | Targets of 24 by 24 px or more; the whole plot can be the target |
| A5 | Small text in charts | Chart text no smaller than the app's smallest readable size; supports dynamic or scaled type on mobile |

## B: Build

| ID | Look for | Usual fix |
| --- | --- | --- |
| B1 | A second chart library, or a library swapped for looks | Keep the one the app has; add one only when none exists, with the owner's yes |
| B2 | Colors, fonts, and formats hard-coded per chart | Theme tokens and one shared formatter and wrapper |
| B3 | Chart sized by a fixed height that clips axes on small screens | Responsive container; change encoding or fall back to a table on narrow widths |
| B4 | New interactivity nobody needs for the workflow (drag, zoom, 3D rotate) | Remove; keep drill-down and cross-filter only where the workflow uses them |
