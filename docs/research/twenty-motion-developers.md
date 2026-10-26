# Twenty motion repository maintainers and source ledger

Last reviewed October 25, 2026 in the [assessment](2026-10-25-twenty-motion-repositories.md).
All entries below are supplied seed destinations. README hashes are blobs, not commits.
Decision IDs, exact adoption pins, coverage and rights limits are in that report.
Recheck exact revision, license, dependencies and required output before project adoption.

| Source / maintainer | README blob | Inspected capability or limit | Decision reference |
| --- | --- | --- | --- |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion/blob/main/README.md), Remotion maintainers | `30df60cc50df64bc3e01da14d40e22b23f312704` | React video and render tooling; special license, not uniformly permissive | T1 / G1 |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/blob/main/README.md), HeyGen | `9090da4ac27bb90d21c93d2db2b95215a952619e` | HTML-to-MP4, agent skills and catalog; README subset only | T1 / G1 |
| [juliangarnier/anime](https://github.com/juliangarnier/anime/blob/master/README.md), Julian Garnier | `14403f081e2ba79daaaa68b09fc4bcf04e0ee5f0` | DOM, SVG and object animation; sponsor-heavy README opening | T2 |
| [pmndrs/react-spring](https://github.com/pmndrs/react-spring/blob/next/README.md), pmndrs | `a6f7a6b801ae27e35cb65aa44a98a39dd31cea46` | React spring animation, web and Three integration | T2 |
| [pixijs/pixijs](https://github.com/pixijs/pixijs/blob/dev/README.md), PixiJS maintainers | `5cc2ce3eeb5ee52c366c633afedf25b7f22e9fee` | GPU 2D graphics; example advances state in a live ticker | G1 |
| [processing/p5.js](https://github.com/processing/p5.js/blob/main/README.md), Processing Foundation and contributors | `b243c9a478d62817637b0cb9ba4eb2de584afd0a` | Creative coding; mouse-driven drawing example is interactive | G1 |
| [paperjs/paper.js](https://github.com/paperjs/paper.js/blob/develop/README.md), Paper.js maintainers | `f969c5c0507768eca0a8ee64ca65a2b94c8bca89` | Canvas vector paths; onFrame example accumulates rotation | G1 |
| [liabru/matter-js](https://github.com/liabru/matter-js/blob/master/README.md), Liam Brummitt and contributors | `ddf11adf53e1e1bc8605510d9789803362d2deec` | 2D rigid-body simulation; selected engine/runner source checked | A1 |
| [mrdoob/three.js](https://github.com/mrdoob/three.js/blob/dev/README.md), Three.js maintainers | `7237aa514f305d2e3011a984673c07921076e2b6` | 3D scenes; README includes WebGL and WebGPU support | G1 |
| [dimforge/rapier](https://github.com/dimforge/rapier/blob/master/README.md), Dimforge | `57a45c700893beae8a46dc61ef03600f932201ea` | 2D and 3D physics, broader than the seed label; determinism conditional | A1 corroboration |
| [oframe/ogl](https://github.com/oframe/ogl/blob/master/README.md), OGL maintainers | `e5534c443723a9c3c001c24eb7c711ca3fe2c08d` | Minimal WebGL abstraction for custom shaders | G1 |
| [tsparticles/tsparticles](https://github.com/tsparticles/tsparticles/blob/main/README.md), tsParticles maintainers | `3f0df13a3e496558d11bfb66ae02262e357cdc4f` | Particle library and framework integrations; opening/contents inspected | G1 |
| [donmccurdy/glTF-Transform](https://github.com/donmccurdy/glTF-Transform/blob/main/README.md), Don McCurdy and contributors | `0378637b45eca667ccfc9b3c596bfc4bce651fd5` | Read/edit/write/optimize glTF; optional encoders and texture changes | G2 |
| [gl-transitions/gl-transitions](https://github.com/gl-transitions/gl-transitions/blob/master/README.md), GL Transitions contributors | `05d8248099907e6c06ca1f2074b74516e1b51f1f` | Shader transition collection and progress contract | G1 |
| [obsproject/obs-studio](https://github.com/obsproject/obs-studio/blob/master/README.rst), OBS Project | `67a4673ff48767c3384791783db2b12ea6ad4130` | Capture, composite, encode, record, stream; README declares GPL v2 or later | G4 |
| [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox/blob/master/README.md), Resemble AI | `b0086550bfae600e6e0c1e65b7387935c4a5bb5d` | TTS family and reference-voice generation; quality/speed claims untested | G3 |
| [Tonejs/Tone.js](https://github.com/Tonejs/Tone.js/blob/dev/README.md), Yotam Mann and contributors | `bd444cf823f64d845ff4c172ca45660fa63b0c62` | Web Audio transport/synths; selected offline buffer implementation checked | A2 |
| [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper/blob/master/README.md), SYSTRAN and contributors | `6fd13e62415d84828784b5e887304631190c2137` | CTranslate2 transcription; benchmark has hardware/configuration limits | G3 |
| [OpenCut-app/OpenCut](https://github.com/OpenCut-app/OpenCut/blob/main/README.md), OpenCut maintainers | `2c715d8e2b99237322f7be93512b603a399155fb` | Rewrite; README labels MCP/headless as coming, classic archived | G4 |
| [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg/blob/master/README.md), FFmpeg developers | `969e9ae2ae0a7bb31dfe22914989c8ec7c1de052` | Media processing, encoding and probing; README notes LGPL/GPL mix | T3 |

Independent corroboration also reviewed MDN contributors' [offline audio rendering](https://developer.mozilla.org/en-US/docs/Web/API/OfflineAudioContext/startRendering).
Disposition: A2 corroboration; recheck on browser or audio export changes. Remotion and
Dimforge supply the other independent corroboration and already have rows above.
