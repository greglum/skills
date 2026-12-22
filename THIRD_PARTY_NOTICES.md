# Third-party notices

This catalog is MIT licensed (see [LICENSE](LICENSE)). The parts listed below adapt work from
other projects. Their licenses and copyright notices follow.

Most skills here are original text. Their `references/sources.md`, `references/provenance.md`,
or `SOURCE.md` files name the projects that informed them; those projects supplied ideas only,
and no text or code from them is bundled.

## skills/to-spec

Adapted from the `to-spec` skill in [mattpocock/skills](https://github.com/mattpocock/skills)
(`skills/engineering/to-spec/SKILL.md`). MIT License, Copyright (c) 2026 Matt Pocock. The full
license text ships in [skills/to-spec/LICENSE](skills/to-spec/LICENSE). The exact upstream
revision was recorded only as an installer folder hash; the newest upstream commit checked was
`5c89081d4bbeb3d039a42093653f90bb698d780e`.

## skills/deslop/scripts/tells.sh

The word and phrase lists adapt the tell lists from:

- [blader/humanizer](https://github.com/blader/humanizer) 3.0.0, revision
  `9862685f575c65a8247f90369951df1b3416e3d6`. MIT License, Copyright (c) 2025 Siqi Chen.
- [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop), revision
  `000650b156983f5159695b441477f4e63b25dc85`. MIT License, Copyright (c) 2026 Peter Yang.
- [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop), revision not recorded.
  MIT License, Copyright (c) 2025 Hardik Pandya.

humanizer's patterns are based on a Wikipedia article. Credit:
["Wikipedia:Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)
by Wikipedia contributors, licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes: `tells.sh` keeps
only short keywords and stock phrases from the article's lists as search patterns. No article
prose is included.

`skills/deslop/vale/.vale.ini` names the write-good, proselint, and Readability Vale styles.
`vale sync` downloads them at run time; they are not bundled.

## skills/animate, skills/review-animations, skills/find-animation-opportunities

The workflow and standards are original text informed by the `find-animation-opportunities`,
`animate`, and `review-animations` skills in
[emilkowalski/skills](https://github.com/emilkowalski/skills), revision
`2d228630ba1446365f614a108cb8252f1feda202`, with later reference notes citing revision
`c8a79627b59d72d764d6ab6f2c87c09a48169833`, which carries the same license file. The fallback easing curves, duration bands, and
spring forms in `skills/animate/references/defaults.md` reuse that project's published values.
MIT License, Copyright (c) 2026 Emil Kowalski; the license text follows under
"License: emilkowalski/skills".

## skills/blender-scene, skills/video-color-grade, skills/creative-direction, skills/text-overlay, skills/motion-film

Runtime Blender gates/export scripts, pure-stdlib Rec.709 LUT grading and Lab matching, seeded
wildcard divergence and brand-spec guidance, strict Mustache overlay rendering and placement
specs, and motion-dynamism / seamless Canvas loop tooling adapt workflows and algorithms from
[scenario-labs/skills](https://github.com/scenario-labs/skills) (`v0.63.0`, revision
`3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b`, checked 2026-11-27). MIT License, Copyright (c) 2026
Scenario Inc.; the license text follows under "License: scenario-labs/skills".

## skills/parallax-story

`SKILL.md` workflow prose is original synthesis, while [skills/parallax-story/references/stage-and-prompts.md](skills/parallax-story/references/stage-and-prompts.md)
(adapting `prompt-recipes.md` with its own adaptation notice) and the zero-dependency Node.js
standard library scripts (`pixel_contrast.mjs`, `rgba_layers.mjs`, `qa_parallax.mjs`, and `qa_browser.mjs`) adapt
the 2.5D scroll-stage recipe, QA runner, WCAG pixel-contrast distribution checks (median, worst-15%,
`3x2` sub-cells, bottom-30% last-line clearance, background luminance variance), and RGBA
despeckle / edge-bleed / alpha-bounds algorithms from
[google-gemini/demolab](https://github.com/google-gemini/demolab) (`skills/nano-banana-parallax`,
`skills/gemini-frontend-design`, `skills/deep-research`, revision
`482f4ef68d6faf4daca4443aca7a63d073f8f21d`, checked 2026-12-08). Apache License, Version 2.0,
Copyright 2026 Google LLC (`https://www.apache.org/licenses/LICENSE-2.0`); the full license text
follows under "License: google-gemini/demolab" and ships alongside the adapted scripts in
[skills/parallax-story/scripts/LICENSE-APACHE-2.0.txt](skills/parallax-story/scripts/LICENSE-APACHE-2.0.txt).
No upstream npm packages (`@google/genai`, `sharp`) are bundled, and each adapted script exports
an `UPSTREAM_NOTICE` carrying Google LLC's copyright notice and summary of local modifications:
provider-agnostic asset sourcing, pure-stdlib PNG encoding/decoding, IEC 61966-2-1 / WCAG 2.1
`0.04045` sRGB linearization threshold, background-only contrast capture, symlink/non-overwrite
and local-only network isolation safety guards, and refusal of installed Google Chrome on macOS.

## skills/blender-scene (Blender 4.x/5.x runtime, QA, and look-dev updates)

Original Python implementations and reference synthesis informed by
[EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) (`v1.4.3`, revision
`6a3a46fe136f`, MIT License, observed 2026-12-09) for Blender 4.x/5.x `bpy` compatibility checks,
material/skin/UV mesh gates, export selectability/triangulation options, and PBR look-dev
references. [EL4CTEO/rust-blender-mcp](https://github.com/EL4CTEO/rust-blender-mcp) (`v0.5.5`,
revision `a54655ba1d94`, Apache-2.0 License) was evaluated as an external bridge reference only and
is not bundled.

## skills/interactive-3d, skills/motion-film, and skills/match-visual-target

Original skill workflows, stdlib scripts (`target_loop.py`, `retime_words.py`, decoded cadence, and
faststart box ordering), and WebGL/WKWebView guidance informed by:

- [MengTo/Skills](https://github.com/MengTo/Skills) (revision `6f5ed48224e2`, MIT License, observed
  2026-12-09; note bundled demo media, fonts, and GSAP runtimes in that archive carry separate
  terms and were not copied).
- [achimala/dream-loop](https://github.com/achimala/dream-loop) (revision `9bddb901f7d0`, MIT
  License, observed 2026-12-09) for fixed-capture visual target convergence and blind comparison
  patterns.

## skills/sound-design and skills/web-app-design

- Original WAV/FFmpeg audio verification (`audit_audio.py`) and role-based cue-timing guidance
  informed by [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) (`v1.0.0`, revision
  `7a7f7c5c70d4`, MIT License, observed 2026-12-09).
- Overlay glass legibility notes informed by [deeplethe/solid-glass](https://github.com/deeplethe/solid-glass)
  (revision `6e8903e494a1`, MIT License, observed 2026-12-09). Zero external prose, audio, shaders,
  or code from these projects is bundled.

## skills/blender-scene, skills/motion-film, skills/interactive-3d, skills/match-visual-target, and skills/produce-film (2026-12-09 3D and motion toolchain upgrade)

Original MIT-licensed scripts in `skills/` (`skills/motion-film/scripts/check_scene_contract.py`,
Python standard library only; `skills/blender-scene/scripts/dump_scene_contract.py`, Blender `bpy`
and `mathutils` plus Python standard library; and `skills/blender-scene/scripts/silhouette_holes.py`,
Python standard-library `zlib`, `struct`, `json`, and `argparse` standalone PNG reader with an
optional Blender `bpy` `--dump-alpha` render mode) and tool-neutral workflow guidance for scene-contract
checking, uncompressed core glTF handoffs, alpha-silhouette inspection, and deterministic render
flags. Zero new external dependencies or bundled third-party code were added to `skills/`. External
tools audited or benchmarked separately (`vork 0.6.3` / `0.9.1`, `@gltf-transform/cli 4.5.1`,
`agentcad v0.8.5`, `Blender 5.2.3 LTS` GPL-3.0, `Angelo 2.3.0` GPL-3.0 read-only DMG audit,
`HyperFrames 0.10.29` Apache-2.0, and `TRELLIS.2` via `sanchez-kim/trellis-silicon` Stage 0) are not
bundled; zero code was copied from GPL-3.0 Angelo (static read-only inspection of Angelo's
`managed_policy.py` documented macOS update-policy behavior only).

## skills/code-film, skills/motion-film, skills/sound-design, and companion refinements (2026-12-12)

Original clean-room Node modules (`skills/code-film/assets/stage/` and `skills/code-film/scripts/`),
Python standard-library scripts (`skills/sound-design/scripts/synth_foley.py` and
`skills/motion-film/scripts/mix_timeline_audio.py`), and workflow references across
`skills/code-film`, `skills/motion-film`, `skills/sound-design`, `skills/creative-direction`,
`skills/interactive-3d`, `skills/text-overlay`, `skills/system-anatomy`, and `skills/produce-film`,
informed by [`kaomei/explainer-video`](https://github.com/kaomei/explainer-video) (revision
`dde4483be8b1276cc06ebeeaae5a454604dfe6f8`, MIT License, observed 2026-12-12). Zero upstream prose,
code, fonts, or media assets from that repository are bundled.

## License: humanizer

```text
MIT License

Copyright (c) 2025 Siqi Chen

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## License: no-ai-slop

```text
MIT License

Copyright (c) 2026 Peter Yang

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## License: stop-slop

```text
MIT License

Copyright (c) 2025 Hardik Pandya

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## License: emilkowalski/skills

```text
MIT License

Copyright (c) 2026 Emil Kowalski

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## License: scenario-labs/skills

```text
MIT License

Copyright (c) 2026 Scenario Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## License: google-gemini/demolab

```text
                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/

   TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

   1. Definitions.

      "License" shall mean the terms and conditions for use, reproduction,
      and distribution as defined by Sections 1 through 9 of this document.

      "Licensor" shall mean the copyright owner or entity authorized by
      the copyright owner that is granting the License.

      "Legal Entity" shall mean the union of the acting entity and all
      other entities that control, are controlled by, or are under common
      control with that entity. For the purposes of this definition,
      "control" means (i) the power, direct or indirect, to cause the
      direction or management of such entity, whether by contract or
      otherwise, or (ii) ownership of fifty percent (50%) or more of the
      outstanding shares, or (iii) beneficial ownership of such entity.

      "You" (or "Your") shall mean an individual or Legal Entity
      exercising permissions granted by this License.

      "Source" form shall mean the preferred form for making modifications,
      including but not limited to software source code, documentation
      source, and configuration files.

      "Object" form shall mean any form resulting from mechanical
      transformation or translation of a Source form, including but
      not limited to compiled object code, generated documentation,
      and conversions to other media types.

      "Work" shall mean the work of authorship, whether in Source or
      Object form, made available under the License, as indicated by a
      copyright notice that is included in or attached to the work
      (an example is provided in the Appendix below).

      "Derivative Works" shall mean any work, whether in Source or Object
      form, that is based on (or derived from) the Work and for which the
      editorial revisions, annotations, elaborations, or other modifications
      represent, as a whole, an original work of authorship. For the purposes
      of this License, Derivative Works shall not include works that remain
      separable from, or merely link (or bind by name) to the interfaces of,
      the Work and Derivative Works thereof.

      "Contribution" shall mean any work of authorship, including
      the original version of the Work and any modifications or additions
      to that Work or Derivative Works thereof, that is intentionally
      submitted to Licensor for inclusion in the Work by the copyright owner
      or by an individual or Legal Entity authorized to submit on behalf of
      the copyright owner. For the purposes of this definition, "submitted"
      means any form of electronic, verbal, or written communication sent
      to the Licensor or its representatives, including but not limited to
      communication on electronic mailing lists, source code control systems,
      and issue tracking systems that are managed by, or on behalf of, the
      Licensor for the purpose of discussing and improving the Work, but
      excluding communication that is conspicuously marked or otherwise
      designated in writing by the copyright owner as "Not a Contribution."

      "Contributor" shall mean Licensor and any individual or Legal Entity
      on behalf of whom a Contribution has been received by Licensor and
      subsequently incorporated within the Work.

   2. Grant of Copyright License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      copyright license to reproduce, prepare Derivative Works of,
      publicly display, publicly perform, sublicense, and distribute the
      Work and such Derivative Works in Source or Object form.

   3. Grant of Patent License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      (except as stated in this section) patent license to make, have made,
      use, offer to sell, sell, import, and otherwise transfer the Work,
      where such license applies only to those patent claims licensable
      by such Contributor that are necessarily infringed by their
      Contribution(s) alone or by combination of their Contribution(s)
      with the Work to which such Contribution(s) was submitted. If You
      institute patent litigation against any entity (including a
      cross-claim or counterclaim in a lawsuit) alleging that the Work
      or a Contribution incorporated within the Work constitutes direct
      or contributory patent infringement, then any patent licenses
      granted to You under this License for that Work shall terminate
      as of the date such litigation is filed.

   4. Redistribution. You may reproduce and distribute copies of the
      Work or Derivative Works thereof in any medium, with or without
      modifications, and in Source or Object form, provided that You
      meet the following conditions:

      (a) You must give any other recipients of the Work or
          Derivative Works a copy of this License; and

      (b) You must cause any modified files to carry prominent notices
          stating that You changed the files; and

      (c) You must retain, in the Source form of any Derivative Works
          that You distribute, all copyright, patent, trademark, and
          attribution notices from the Source form of the Work,
          excluding those notices that do not pertain to any part of
          the Derivative Works; and

      (d) If the Work includes a "NOTICE" text file as part of its
          distribution, then any Derivative Works that You distribute must
          include a readable copy of the attribution notices contained
          within such NOTICE file, excluding those notices that do not
          pertain to any part of the Derivative Works, in at least one
          of the following places: within a NOTICE text file distributed
          as part of the Derivative Works; within the Source form or
          documentation, if provided along with the Derivative Works; or,
          within a display generated by the Derivative Works, if and
          wherever such third-party notices normally appear. The contents
          of the NOTICE file are for informational purposes only and
          do not modify the License. You may add Your own attribution
          notices within Derivative Works that You distribute, alongside
          or as an addendum to the NOTICE text from the Work, provided
          that such additional attribution notices cannot be construed
          as modifying the License.

      You may add Your own copyright statement to Your modifications and
      may provide additional or different license terms and conditions
      for use, reproduction, or distribution of Your modifications, or
      for any such Derivative Works as a whole, provided Your use,
      reproduction, and distribution of the Work otherwise complies with
      the conditions stated in this License.

   5. Submission of Contributions. Unless You explicitly state otherwise,
      any Contribution intentionally submitted for inclusion in the Work
      by You to the Licensor shall be under the terms and conditions of
      this License, without any additional terms or conditions.
      Notwithstanding the above, nothing herein shall supersede or modify
      the terms of any separate license agreement you may have executed
      with Licensor regarding such Contributions.

   6. Trademarks. This License does not grant permission to use the trade
      names, trademarks, service marks, or product names of the Licensor,
      except as required for reasonable and customary use in describing the
      origin of the Work and reproducing the content of the NOTICE file.

   7. Disclaimer of Warranty. Unless required by applicable law or
      agreed to in writing, Licensor provides the Work (and each
      Contributor provides its Contributions) on an "AS IS" BASIS,
      WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
      implied, including, without limitation, any warranties or conditions
      of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
      PARTICULAR PURPOSE. You are solely responsible for determining the
      appropriateness of using or redistributing the Work and assume any
      risks associated with Your exercise of permissions under this License.

   8. Limitation of Liability. In no event and under no legal theory,
      whether in tort (including negligence), contract, or otherwise,
      unless required by applicable law (such as deliberate and grossly
      negligent acts) or agreed to in writing, shall any Contributor be
      liable to You for damages, including any direct, indirect, special,
      incidental, or consequential damages of any character arising as a
      result of this License or out of the use or inability to use the
      Work (including but not limited to damages for loss of goodwill,
      work stoppage, computer failure or malfunction, or any and all
      other commercial damages or losses), even if such Contributor
      has been advised of the possibility of such damages.

   9. Accepting Warranty or Additional Liability. While redistributing
      the Work or Derivative Works thereof, You may choose to offer,
      and charge a fee for, acceptance of support, warranty, indemnity,
      or other liability obligations and/or rights consistent with this
      License. However, in accepting such obligations, You may act only
      on Your own behalf and on Your sole responsibility, not on behalf
      of any other Contributor, and only if You agree to indemnify,
      defend, and hold each Contributor harmless for any liability
      incurred by, or claims asserted against, such Contributor by reason
      of your accepting any such warranty or additional liability.

   END OF TERMS AND CONDITIONS

   APPENDIX: How to apply the Apache License to your work.

      To apply the Apache License to your work, attach the following
      boilerplate notice, with the fields enclosed by brackets "[]"
      replaced with your own identifying information. (Don't include
      the brackets!)  The text should be enclosed in the appropriate
      comment syntax for the file format. We also recommend that a
      file or class name and description of purpose be included on the
      same "printed page" as the copyright notice for easier
      identification within third-party archives.

   Copyright [yyyy] [name of copyright owner]

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
```
