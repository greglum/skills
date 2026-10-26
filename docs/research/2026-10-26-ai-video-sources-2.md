# AI video sources: models 6 to 10

October 26, 2026. Companion to the [round report](2026-10-26-ai-video-stack.md).
Pinned implementation and documentation inspection. No inference, training, visual quality
comparison or model installation was performed.

## 6. CogVideoX

**Identity.** The supplied THUDM/CogVideo source now resolves to zai-org/CogVideo.
[README.md](https://github.com/zai-org/CogVideo/blob/7a1af7154511e0ce4e4be8d62faa8c5e5a3532d2/README.md) at `7a1af7154511e0ce4e4be8d62faa8c5e5a3532d2`,
commit 2025-11-04T11:15:43Z. This repository contains older CogVideo material as
well as CogVideoX and CogVideoX1.5. Those generations must stay distinct.

**Delivered mechanism.** The
[CLI implementation](https://github.com/zai-org/CogVideo/blob/7a1af7154511e0ce4e4be8d62faa8c5e5a3532d2/inference/cli_demo.py) loads different Diffusers
pipelines for text-to-video, image-to-video and video-to-video. It selects a model resolution,
loads image/video inputs where applicable, configures scheduler and optional adapters, enables
sequential offload and VAE memory optimizations, creates a seeded generator, and exports frames.
Width/height behavior and frame/fps conventions vary by family. Its current CLI defaults point
to 1.5 rather than proving that an older 2B/5B invocation shares those settings.

**Resources.** README memory tables report markedly different SAT and Diffusers numbers.
The accompanying notes say the memory optimization measurements were tested on A100/H100,
enable offload/slicing/tiling, and can incur substantial speed cost. That is not evidence that
every consumer GPU reaches the table's minimum. The notes themselves give differing speed
multipliers, so this report adopts no numeric speedup. The
[CogVideoX paper abstract](https://arxiv.org/abs/2408.06072v3) supports the expert-transformer
and spatiotemporal-VAE architecture; it does not validate our machine or task.

**Rights.** [Code license](https://github.com/zai-org/CogVideo/blob/7a1af7154511e0ce4e4be8d62faa8c5e5a3532d2/LICENSE) is Apache-2.0. README Model-License
explicitly distinguishes Apache-2.0 2B weights from the 5B model's custom terms.
[Repository model license](https://github.com/zai-org/CogVideo/blob/7a1af7154511e0ce4e4be8d62faa8c5e5a3532d2/MODEL_LICENSE) and the actual
[5B checkpoint license](https://huggingface.co/zai-org/CogVideoX-5b/blob/main/LICENSE),
observed today, require commercial registration/basic authorization and additional licensing
above their stated monthly visit threshold. Do not extend the 2B permission to 5B, I2V,
1.5, auxiliary models or downstream derivatives without reading their own terms.

**Catalog consequence.** R2 retains per-variant rights checking; A1 adds effective settings and
state-aware seed comparisons. G2 records absent T2V/I2V/V2V execution and G3 absent fine-tuning.
This is a useful Python research candidate, not evidence for adding a second film editor.

## 7. LTX-Video

**Identity.** [README.md](https://github.com/Lightricks/LTX-Video/blob/4b2d053057623ddd4d0a1d3e9cd28890e9ef487f/README.md) at
`4b2d053057623ddd4d0a1d3e9cd28890e9ef487f`, commit 2026-01-05T22:37:06Z.
[License](https://github.com/Lightricks/LTX-Video/blob/4b2d053057623ddd4d0a1d3e9cd28890e9ef487f/LICENSE): Apache-2.0 code; checkpoint terms separate.
The README explicitly directs primary development to
[LTX-2](https://github.com/Lightricks/LTX-2), checked as a living successor route today.

**Delivered mechanism.** The root [entrypoint](https://github.com/Lightricks/LTX-Video/blob/4b2d053057623ddd4d0a1d3e9cd28890e9ef487f/inference.py)
delegates to [ltx_video/inference.py](https://github.com/Lightricks/LTX-Video/blob/4b2d053057623ddd4d0a1d3e9cd28890e9ef487f/ltx_video/inference.py).
The latter resolves checkpoint/configuration, loads conditioning media and validates counts,
strengths and start-frame indices. It pads spatial dimensions to 32-pixel groups and temporal
length to 8k+1, invokes the video pipeline, crops back to the requested shape and writes images
or MP4 frames at the configured rate. It supports multiple conditioning media, extension and
separate full/distilled/FP8 configurations. A control LoRA is another dependency, not a generic
editing capability automatically included in every checkpoint.

**Important source mismatch.** The README introduction now uses synchronized-audio/native-4K
language alongside its successor announcement. The inspected legacy entrypoint writes video
frames and contains no audio-generation/mux path. That path therefore does not establish an
LTX-Video 0.9.x audio-video guarantee. The
[original paper abstract](https://arxiv.org/abs/2501.00103) describes highly compressed video
latents and an H100 timing result, not proof that the original CLI delivers every current
successor claim. The README's community acceleration examples also describe separate projects.

**Rights and adoption.** The README names an OpenRail-M transition, while the linked
[0.9.5 checkpoint license](https://huggingface.co/Lightricks/LTX-Video/blob/main/ltx-video-2b-v0.9.5.license.txt)
permits commercial use subject to its use and distribution restrictions. That observation
does not clear other checkpoints; Apache code is not a substitute. A1 adopts conditioning
provenance and requested/effective shape verification. G2 covers generation/conditioning;
G3 covers training. No successor
migration, real-time claim, audio capability or checkpoint clearance is adopted.

## 8. Mochi

**Identity.** genmoai/models redirects to genmoai/mochi.
[README.md](https://github.com/genmoai/mochi/blob/15c9bad662df1fa3e7b53136423695b286484c08/README.md) at `15c9bad662df1fa3e7b53136423695b286484c08`,
commit 2026-10-22T23:35:02Z. [License](https://github.com/genmoai/mochi/blob/15c9bad662df1fa3e7b53136423695b286484c08/LICENSE): Apache-2.0.
The [Mochi 1 preview model card](https://huggingface.co/genmo/mochi-1-preview/blob/main/README.md),
Genmo, observed today, also labels the preview Apache-2.0. That is not clearance of arbitrary
inputs, likenesses or redistributed demo media.

**Delivered mechanism.** A 10B text-to-video model with single/multi-GPU pipelines, a composable
API, a CLI, a Gradio interface and LoRA training examples. The
[CLI](https://github.com/genmoai/mochi/blob/15c9bad662df1fa3e7b53136423695b286484c08/demos/cli.py) constructs sigma/guidance schedules, invokes the
pipeline, saves a video and writes a JSON sidecar of sampling inputs. Its
[save helper](https://github.com/genmoai/mochi/blob/15c9bad662df1fa3e7b53136423695b286484c08/src/genmo/lib/utils.py) uses 30 fps by default.
The sidecar is useful machinery but does not by itself pin all runtime/model/encoder identity.
The [API example](https://github.com/genmoai/mochi/blob/15c9bad662df1fa3e7b53136423695b286484c08/demos/api_example.py) demonstrates a native
single-GPU generation path, not a general video editor.

**Resources and known limits.** Native README: about 60 GB single-GPU VRAM and an H100
recommendation. Model-card Diffusers examples instead report 42 GB and a lower-precision
22 GB path. The same card still describes an older install/API layout, while the current
repository adds a locked dependency refresh. These are different implementation/configuration
snapshots, not contradictory universal minima. Neither CPU media-helper tests nor dependency
resolution proves GPU inference on the refreshed runtime.

The README explicitly reports 480p preview output, extreme-motion distortions and weaker
animated-style performance. The model card is another Genmo publication, not independent
corroboration of output quality. Consumer-memory wrappers are separate execution paths.
No downloaded clip was watched or evaluated in this round.

**Catalog consequence.** A1 adopts per-take input/output identity and qualifies implementation
differences. G2 covers absent native inference; G3 absent LoRA training. Retain it as a candidate
for a photorealistic illustrative shot under a measured trial. Reject equating its
permissive source with low resource cost, a tested install or reliable cartoon animation.

## 9. VideoCrafter

**Identity.** [README.md](https://github.com/AILab-CVC/VideoCrafter/blob/f6c7f7f28f71d3069a9ee0e002d2f4b019eb78f6/README.md) at
`f6c7f7f28f71d3069a9ee0e002d2f4b019eb78f6`, commit 2026-01-09T15:01:22Z.
The README mixes VideoCrafter2 T2V and earlier VideoCrafter1 T2V/I2V paths and directs dedicated
high-resolution I2V interest to DynamiCrafter. A project-family name does not make the weights
interchangeable.

**Delivered mechanism.** Checkpoint/config-driven research inference, prompt batches, image
conditioning and a Gradio demonstration. The
[inference script](https://github.com/AILab-CVC/VideoCrafter/blob/f6c7f7f28f71d3069a9ee0e002d2f4b019eb78f6/scripts/evaluation/inference.py) loads a
configured model and checkpoint, asserts valid dimensions and input presence/counts, performs
sampling and saves videos. It has distinct `fps` conditioning and `savefps` output arguments.
Changing the encoded rate can therefore change playback without changing model conditioning.
Its script validates dimensions as multiples of 16; other families have different rules.

The [VideoCrafter2 paper abstract](https://arxiv.org/abs/2401.09047) concerns improving training
with limited video data and high-quality images. It is evidence of research design and
author-reported evaluation, not an independently verified modern production advantage.

**Rights are material.** The pinned [License file](https://github.com/AILab-CVC/VideoCrafter/blob/f6c7f7f28f71d3069a9ee0e002d2f4b019eb78f6/License)
starts with Apache-style text but adds section 10 restricting commercial use. Its opening
scope names VideoCrafter1, while the README disclaimer limits the repository to personal,
research and non-commercial purposes. The actual terms need component-specific resolution;
a standard Apache badge would be misleading. Independent search returned conflicting
third-party summaries, including one claiming there is no license file. The retrieved pinned
file directly disproves that claim. No code or assets were copied.

**Catalog consequence.** A1 adds generation-versus-encoded-rate checking. R2 retains rights
qualification. G2 records absent inference, and X1 rejects blanket commercial-use advice.
Keep a research comparison possible under appropriate terms; there is no supported reason to
adopt this as the catalog's default generator or migrate a renderer.

## 10. AnimateDiff

**Identity.** [README.md](https://github.com/guoyww/AnimateDiff/blob/e92bd5671ba62c0d774a32951453e328018b7c5b/README.md) at
`e92bd5671ba62c0d774a32951453e328018b7c5b`, commit 2024-07-17T08:19:47Z.
[Code license](https://github.com/guoyww/AnimateDiff/blob/e92bd5671ba62c0d774a32951453e328018b7c5b/LICENSE.txt): Apache-2.0. Base models, personalized
checkpoints, adapters, condition encoders and supplied images need separate review.

**Delivered mechanism.** A temporal motion module added to compatible personalized diffusion
models, with MotionLoRA camera-pattern controls and SparseCtrl RGB/sketch conditioning.
The [sampling script](https://github.com/guoyww/AnimateDiff/blob/e92bd5671ba62c0d774a32951453e328018b7c5b/scripts/animate.py) loads a base
2D model into a 3D UNet, optionally creates/loads SparseCtrl, applies model and motion weights,
seeds sampling, saves GIFs and records resolved random seeds in config.yaml.
The [I2V configuration](https://github.com/guoyww/AnimateDiff/blob/e92bd5671ba62c0d774a32951453e328018b7c5b/configs/prompts/3_sparsectrl/3_1_sparsectrl_i2v.yaml)
makes the conditioning assets and module dependencies concrete. The inspected main path is
CUDA-oriented and GIF-producing, not a universal image animator or ready MP4 production service.

**Limitations and independent check.** README v3 notes flicker, weaker generic T2V quality and
recommends conditioning images from the same community model for style alignment. SDXL is a
separate beta branch; its resource estimate should not be transferred to the SD1.5 main path.
The [AnimateDiff abstract](https://arxiv.org/abs/2307.04725v2) confirms that transfer depends on
models originating from the same base. The
[SparseCtrl abstract](https://arxiv.org/abs/2311.16933v1) explains sparse structure conditioning
through an additional encoder. Both are original-author evidence, not outside quality proof.
Image conditioning does not guarantee that arbitrary input identity or endpoint motion survives.

**Catalog consequence.** A1 adds explicit control requirements and conditioning review.
G2 records missing module-based generation; G3 records missing model adaptation/training.
Retain its distinct role for an existing compatible diffusion workflow. Reject the post's
possible reading that any image can be animated faithfully by installing this one repository.
No new AnimateDiff skill, base checkpoint, adapter or encoder was introduced.
