# TileRT

TileRT's public architecture descriptions focus on tile-level execution and low-latency model serving. The useful question is what happens between pieces of device work, beyond the fusion of a bias or activation into one operator.

## 1. Follow two dependent tiles

Consider a **constructed** computation where an operator produces tiles 0 and 1, and a downstream operation can consume a tile once its own dependencies are ready.

```text
Coarse boundary:
    Finish producer work → finish boundary coordination → start consumer.

Eligible tile-level overlap:
    Produce tile 0 → tile 0 becomes ready → consume tile 0.
    Meanwhile, independent producer work can prepare tile 1.
```

Whether this overlap is legal depends on actual dependencies and storage lifetime. The example does not assert that every model operation streams this way or that every intermediate stays on chip.

## 2. Read the execution-worker illustration

![Original TileRT tile and worker architecture](../assets/tilert-workers.png)

*TileRT Team, “Speed as the Next Scaling Law.” Original public architecture image.*

Locate the operator decomposition, tile tasks and execution workers. The authors describe persistent execution with overlap among computation, data movement and communication. Persistent workers stay active across pieces of work rather than requiring an equivalent host launch for every piece. [Architecture article](https://www.tilert.ai/blog/speed-as-the-next-scaling-law.html)

This is the authors' architecture account. Our review covers selected public wrappers and descriptions, not an audit of every compiler/backend component.

## 3. Follow a request through a real serving boundary

![Original TileRT and vLLM prefill/decode integration diagram](../assets/tilert-vllm.png)

*TileRT Team, “From Raw Speed to Composability.” Original public integration figure.*

Take a request marked as latency-critical. In the diagram, the router marks transfer parameters. It still goes through the shared vLLM prefill pool. The connector directs its state transfer to a TileRT decode pool. Unmarked requests can follow the native path to a vLLM decode pool.

Prefill processes the supplied prompt; decode generates subsequent tokens using the accumulated state. Transfer and ownership between those phases matter even when the decode engine is fast. The diagram shows cooperation between engines, not the entire serving system turned into one GPU kernel. [Integration article](https://www.tilert.ai/blog/tilert-vllm-disaggregation.html)

## 4. Distinguish the metrics before discussing a gain

| Observation | Metric it could affect | What it does not establish alone |
| --- | --- | --- |
| Smaller gaps between decode operations | Time per output token for a request | Best total throughput under heavy concurrency |
| More requests sharing a batching engine | Aggregate output tokens/s | Lowest latency for each individual stream |
| Faster state transfer | Prefill/decode transition contribution | Faster arithmetic inside every kernel |
| Different multi-token prediction settings | Tokens produced per iteration and output timing | A compiler-only effect |

Public Python loading code selects compatible backend libraries and model support. It does not establish that the full implementation is available as source. Any numerical comparison needs model, precision, hardware, context, concurrency, MTP settings and baseline. [Pinned loader](https://github.com/tile-ai/TileRT/blob/0ea19371f120977761bfa0cf6a2d08415d8fce0e/tilert/__init__.py)

The change being discussed is device/runtime scheduling within a serving contract. It is separate from changing the number of LLM calls in an agent workflow.

Further reading: [local review](../../../research/TileRT%20-%20Tile-level%20execution%20and%20cross-layer%20scheduling.md).
