# TileRT: tile execution and serving integration

**Open when the main discussion mentions:** persistent execution, tile-level scheduling, low-latency decode or cooperation between compute, communication and serving.

## Open first

[Architecture article](https://www.tilert.ai/blog/speed-as-the-next-scaling-law.html) · [vLLM integration article](https://www.tilert.ai/blog/tilert-vllm-disaggregation.html) · [Pinned public overview](https://github.com/tile-ai/TileRT/blob/0ea19371f120977761bfa0cf6a2d08415d8fce0e/README.md) · [Existing review](../../../research/TileRT%20-%20Tile-level%20execution%20and%20cross-layer%20scheduling.md)

## Example to examine: from operators to tile work

![Original TileRT architecture illustration: tile tasks, warp groups and specialized workers](../assets/tilert-workers.png)

*Source: TileRT Team, “Speed as the Next Scaling Law,” architecture section; public image retrieved 2026-12-03.*

Locate the operator decomposition, the mapping to execution workers and the distinct responsibilities. The authors describe persistent execution with tile-granular overlap of computation, data movement and communication. The figure is their architecture account, not a reconstruction from a fully inspected open compiler.

## Example to examine: a serving boundary still exists

![Original TileRT/vLLM PD integration diagram showing shared prefill and separate decode routes](../assets/tilert-vllm.png)

*Source: TileRT Team, “From Raw Speed to Composability,” public integration diagram retrieved 2026-12-03.*

Follow a marked request through the shared vLLM prefill pool, connector/state transfer and TileRT decode pool. Unmarked traffic can retain the native decode route. This example concerns cooperation across engines; it does not turn the entire serving system into one kernel. See the article for connector ownership, state transfer and matching MTP settings.

## Inputs, outputs and control

| Boundary | What the reviewed material exposes |
| --- | --- |
| Public runtime entry | Supported model weights and generation settings. |
| Weight/backend setup | Device-specific weight preparation and selection of a model-specific backend library. |
| Device execution | Persistent tile work under the supported model/backend contract. |
| Serving integration | Existing serving facilities cooperate with selected decode execution. |
| Output to the user | Generated responses, evaluated under their request/load conditions. |

The [public loader](https://github.com/tile-ai/TileRT/blob/0ea19371f120977761bfa0cf6a2d08415d8fce0e/tilert/__init__.py) checks PyTorch flavor/version compatibility and selects backend libraries. A Python wrapper does not establish that the complete compiler/kernels are available as source.

## Evidence and limits

The review covers selected public wrappers and author-written architecture descriptions, not a backend/compiler audit or reproduced benchmark. Persistent execution does not by itself establish that every intermediate remains on chip, nor that every model benefits from the same schedule.

Keep **per-request latency** separate from **aggregate throughput**. Time per output token, tokens/s for one stream and tokens/s under load are different measures. Any numerical comparison needs the model, precision, context, MTP status, hardware, batch/concurrency and baseline. A model-system co-design result cannot be assigned solely to a compiler transformation.

## Discussion prompts

- Which boundary disappears, and which remains in the illustrated integration?
- Is the opportunity in a kernel, tile schedule, communication path or serving policy?
- What metric would change if idle gaps shrink but arithmetic stays the same?
- Which implementation details are visible in public source, and which are only described by the authors?

**Next useful comparison:** [Megakernel boundary selection](10-megakernel-boundaries.md) shows a case where splitting persistent execution improves first-output latency.
