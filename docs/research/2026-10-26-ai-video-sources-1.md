# AI video sources: workflow tools and models 1 to 5

October 26, 2026. Companion to the [round report](2026-10-26-ai-video-stack.md).
Pinned source inspection, with no model execution. These are role and implementation findings,
not a ranking. Line references below refer to the linked immutable revisions.

## 1. ComfyUI

**Identity.** The abbreviated comfyanonymous URL resolves to the maintained
Comfy-Org/ComfyUI project. [README.md](https://github.com/Comfy-Org/ComfyUI/blob/0b05cd8a3683cbf0c291b1472bb8b64da41de9ae/README.md) at
`0b05cd8a3683cbf0c291b1472bb8b64da41de9ae`, commit 2026-10-26T06:46:25Z.
[License](https://github.com/Comfy-Org/ComfyUI/blob/0b05cd8a3683cbf0c291b1472bb8b64da41de9ae/LICENSE): GPL-3.0. Individual models and custom nodes
have their own terms.

**Delivered mechanism.** A graph runtime, visual workflow authoring, reusable subgraphs and
queued API execution. It integrates multiple generators; it is not another competing weight
family. The [API example](https://github.com/Comfy-Org/ComfyUI/blob/0b05cd8a3683cbf0c291b1472bb8b64da41de9ae/script_examples/websockets_api_example.py)
submits a graph with a prompt ID, waits for its execution event and retrieves outputs through
history. [Execution source](https://github.com/Comfy-Org/ComfyUI/blob/0b05cd8a3683cbf0c291b1472bb8b64da41de9ae/execution.py) validates node inputs,
reuses cached graph results and emits success, interruption and error events. The example
retrieves images; it is not a ready-made production video-job client. A video workflow still
needs the correct model, node definitions and video save/output path.

**Operational limits.** The README documents partial graph execution and separate frontend,
desktop and core releases. A saved graph does not package every checkpoint, extension or runtime
dependency. Pin those identities for a handoff. The broad low-VRAM marketing language does not
establish a minimum for any selected video graph.

The [Partner Nodes documentation](https://docs.comfy.org/tutorials/partner-nodes/overview),
Comfy Org, observed today, documents external API calls and credit requirements. It is separate
from the post's evidence chain but still a vendor source. The pinned
[CLI definitions](https://github.com/Comfy-Org/ComfyUI/blob/0b05cd8a3683cbf0c291b1472bb8b64da41de9ae/comfy/cli_args.py) distinguish disabling paid nodes
from the offline frontend CSP. Neither statement certifies arbitrary extension code as
network-isolated. No custom-node dependency or supply-chain audit was performed.

**Catalog consequence.** G1: graph authoring, model execution and job management are absent
from motion-film. Its production procedure can consume an accepted clip, but cannot supply
ComfyUI's editor or inference runtime. Retain existing film ownership; qualify the chosen graph
and all data destinations before a later shot trial. No graph engine or installer adopted.

## 2. Diffusers

**Identity.** [README.md](https://github.com/huggingface/diffusers/blob/74a2fddea5060391cca123e36d55bccb887630f7/README.md) at
`74a2fddea5060391cca123e36d55bccb887630f7`, commit 2026-10-26T08:55:32Z.
[License](https://github.com/huggingface/diffusers/blob/74a2fddea5060391cca123e36d55bccb887630f7/LICENSE): Apache-2.0 library code.
The source identifies itself as `0.42.0.dev0`; this pin is not a stable release recommendation.

**Delivered mechanism.** Python pipelines combine text encoders, denoisers, VAEs and schedulers;
model components can also be used directly. This is a programmatic alternative to graph
authoring and often a second implementation of the same model. A Diffusers integration does
not mean a model's original repository is installed or has identical defaults.

Inspected the [Wan pipeline](https://github.com/huggingface/diffusers/blob/74a2fddea5060391cca123e36d55bccb887630f7/src/diffusers/pipelines/wan/pipeline_wan.py).
Its input checks reject missing/conflicting prompts and unsuitable dimensions. Its call path
also adjusts frame counts to the VAE's temporal grouping and can round spatial dimensions to
patch multiples before denoising, VAE decode and returning frames. Encoded video remains a
separate export. These observations concern this pipeline, not every Diffusers model.

**Repeatability and resources.** The pinned
[random-state guide](https://github.com/huggingface/diffusers/blob/74a2fddea5060391cca123e36d55bccb887630f7/docs/source/en/using-diffusers/reusing_seeds.md)
explains that a Generator advances state when consumed. Reusing the same object is not the
same-seed comparison a user may expect. [PyTorch's versioned reproducibility notes](https://docs.pytorch.org/docs/2.14/notes/randomness.html)
independently warn against cross-release/platform pixel guarantees. Context7 resolved
`/huggingface/diffusers/v0.35.1`; its memory documentation distinguishes model offload from
slower submodule-level sequential offload. That older version corroborates the tradeoff,
not the exact API of the current development pin.

**Catalog consequence.** A1 adopts requested-versus-effective generation settings and preserves
accepted bytes. G2 records missing direct inference orchestration. The catalog's existing
metadata probe can verify an encoded clip, but does not run a diffusion pipeline. No dependency,
pipeline wrapper, device default or model choice was added.

## 3. Open-Sora

**Identity.** [README.md](https://github.com/hpcaitech/Open-Sora/blob/7ad6a96a135feb81f755c84fb391818718f6beb2/README.md) at
`7ad6a96a135feb81f755c84fb391818718f6beb2`, commit 2026-04-09T01:52:40Z.
This is HPC-AI Tech's Open-Sora, not Open-Sora-Plan or OpenAI Sora.
[License](https://github.com/hpcaitech/Open-Sora/blob/7ad6a96a135feb81f755c84fb391818718f6beb2/LICENSE): Apache-2.0 first-party terms followed by
third-party notices including Hunyuan terms. The first heading is not the entire rights picture.

**Delivered mechanism.** An inference, data and training research stack. The current quickstart
uses an 11B model with 256px and 768px paths. The
[inference entrypoint](https://github.com/hpcaitech/Open-Sora/blob/7ad6a96a135feb81f755c84fb391818718f6beb2/scripts/diffusion/inference.py)
loads configuration, initializes distributed execution, prepares model/text/VAE components,
loads prompts or CSV input, samples and saves results. The
[T2I2V configuration](https://github.com/hpcaitech/Open-Sora/blob/7ad6a96a135feb81f755c84fb391818718f6beb2/configs/diffusion/inference/t2i2v_256px.py)
selects a staged image-to-video path. That path can introduce additional image-model weights
and loading cost. It is not a lightweight text-to-video command independent of configuration.

**Conditions and contrary evidence.** README efficiency results name H100/H800, 50 steps,
offload/parallel settings, and report 52.5 GB peak GPU memory for its one-GPU 256px example and
60.3 GB for 768px. These are reported configurations, not universal minima. The
[Open-Sora 2.0 paper abstract](https://arxiv.org/abs/2503.09642v3) confirms its training-system
purpose; its headline training budget is not inference or film-production cost.

README prompt refinement and dynamic motion scoring use an external API. The
[refinement implementation](https://github.com/hpcaitech/Open-Sora/blob/7ad6a96a135feb81f755c84fb391818718f6beb2/opensora/utils/prompt_refine.py)
constructs an OpenAI client and has image-conditioned request branches. Optional refinement
can therefore change both effective inputs and data destinations. No client was called here.
Model frame-count and resolution restrictions also differ from the other entries.

**Catalog consequence.** A1 strengthens nested-tool and effective-input checks. G2 covers
missing model execution; G3 covers missing training/data preparation. An existing film renderer
is not a training framework. Retain this as a research candidate for a task needing that
machinery, without introducing a training subsystem into the catalog.

## 4. Wan2.1

**Identity.** [README.md](https://github.com/Wan-Video/Wan2.1/blob/9737cba9c1c3c4d04b33fcad41c111989865d315/README.md) at
`9737cba9c1c3c4d04b33fcad41c111989865d315`, commit 2026-03-05T09:38:07Z.
[License](https://github.com/Wan-Video/Wan2.1/blob/9737cba9c1c3c4d04b33fcad41c111989865d315/LICENSE.txt): Apache-2.0 code.
The supplied list names 2.1; the prior cinematic review's Wan2.2 is a different source.

**Delivered mechanism.** Multiple checkpoints/tasks, not one interchangeable model:
1.3B/14B text-to-video, 14B image-to-video, first/last-frame conditioning, and VACE editing
paths. [generate.py](https://github.com/Wan-Video/Wan2.1/blob/9737cba9c1c3c4d04b33fcad41c111989865d315/generate.py) validates task-specific arguments,
resolves a random seed when needed, chooses the generator, prepares conditioning and writes
media. Text-only and image-conditioned checkpoints are not substitutes. The README recommends
480P for 1.3B because its 720P behavior is less stable.

**Resources and prompt provenance.** The README's 8.19 GB figure and roughly four-minute
five-second 480P example apply to the 1.3B route and its reported hardware. The efficiency
notes specify offload and CPU T5 settings and exclude prompt extension from timed tests.
Neither number establishes a 14B minimum or complete workflow time.

[Prompt extension](https://github.com/Wan-Video/Wan2.1/blob/9737cba9c1c3c4d04b33fcad41c111989865d315/wan/utils/prompt_extend.py) supports local Qwen
and external DashScope, including image-conditioned requests. In generate.py lines 337-358,
a successful rewrite replaces the prompt; failure falls back to the original. A prompt string
saved before that step can misidentify the actual generation input. The
[Wan technical report abstract](https://arxiv.org/abs/2503.20314v2) corroborates the two-size
family and task breadth; its performance claims remain author-reported, not an independent
comparison against our shots.

**Catalog consequence.** A1 adds effective prompt, fallback and destination recording.
G2 covers absent video inference and editing. Retain task-specific selection and exact weight
terms; reject replacing the named 2.1 source with a newer family or transferring the 1.3B
resource claim to every task. No weights or prompt expander were installed.

## 5. HunyuanVideo

**Identity.** [README.md](https://github.com/Tencent-Hunyuan/HunyuanVideo/blob/4eda9cb44c3be82a6b9c4261897cb6bd3cfb084e/README.md) at
`4eda9cb44c3be82a6b9c4261897cb6bd3cfb084e`, commit 2026-10-08T08:57:06Z.
[License](https://github.com/Tencent-Hunyuan/HunyuanVideo/blob/4eda9cb44c3be82a6b9c4261897cb6bd3cfb084e/LICENSE.txt): Tencent Hunyuan Community License.
The README points to HunyuanVideo-1.5 as a separate project. This assessment keeps the original
repository as the source rather than silently importing the successor's resource claims.

**Delivered mechanism.** Original text-to-video sampling and supporting encoder/VAE/model
infrastructure, with CPU offload, FP8 and distributed examples. The
[sample entrypoint](https://github.com/Tencent-Hunyuan/HunyuanVideo/blob/4eda9cb44c3be82a6b9c4261897cb6bd3cfb084e/sample_video.py)
checks its model directory, loads HunyuanVideoSampler, passes explicit dimensions, video length,
guidance, steps and seed, and saves returned samples at 24 fps. It does not by itself implement
editing, narration, captions or a finished film. The
[paper abstract](https://arxiv.org/abs/2412.03603v6) identifies the over-13B training framework;
its comparative output claims are author-reported.

**Resources and rights.** README batch-one requirements are 60 GB for 720x1280x129 and
45 GB for 544x960x129, with an 80 GB GPU recommendation. Separate FP8 and CPU-offload routes
need their own measurement. The inspected license defines a territory excluding EU, UK and
South Korea, includes output/display restrictions, a large-service commercial condition and
public generated-content identification obligations. These are material restrictions in
the source, not a project-specific clearance or a claim about enforceability. The license's
statement that Tencent claims no output rights does not cancel its other terms.

**Catalog consequence.** R2 retains exact component/output rights review already present in
production.md. G2 records missing inference rather than claiming procedural parity.
Keep the source as a conditional candidate with its own runtime and rights checks. Reject a
blanket permissive/open-source label or using the successor's hardware number for this pipeline.
No source code, weights, demo footage or model-specific procedure was adapted.
