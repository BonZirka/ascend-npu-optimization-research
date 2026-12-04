# Stanford / Gimlet and agent IR

This chapter changes the question from “which calls should run?” to “what information must a compiler see to place the work across resources?” The Stanford/Gimlet paper is a system-design proposal with preliminary evaluation, not a released general-purpose agent dialect established by our review.

## 1. Start with a visible request dependency

Use a **constructed** document-answering application: retrieve relevant passages, prepare a prompt, invoke a model and return a response. Retrieval must supply the passages before the model can use them. Different resources may suit retrieval, prompt preparation and model execution.

```text
Question → retrieve passages → build prompt → llm.call → response
             tool / CPU work                   accelerator work
```

The arrow into `llm.call` hides more work than a scheduler may want to treat as one indivisible block.

## 2. Inspect the authors' successive representations

![Original Stanford and Gimlet Figure 7](../assets/workflow-ir-figure7.png)

*Original Figure 7, PDF p.16, Efficient and Scalable Agentic AI with Heterogeneous Systems.*

Read panel (a) as a high-level interface naming an agent, tools and memory. Panel (b) exposes agent-level model/tool operations and dependencies. Panel (c) exposes more detailed model execution, including prefill/decode, expert-related work and communication.

Prefill processes the input prompt; decoding produces subsequent output tokens. Decomposing them exposes different resource demands. It does not make them independent or remove the state that must pass between them. The paper proposes cost-aware placement across heterogeneous resources. [§§4–5](https://arxiv.org/abs/2507.19635v1)

## 3. Ask what a new placement costs

Suppose an execution arrangement moves a component to a different device. The calculation must include its compute behavior, memory needs, data transfer and resource availability. A fast isolated device operation can lose its advantage after transfer or coordination.

The possible output is an execution arrangement across resources. Figure 7 is an architectural illustration, not an exported runnable artifact in the reviewed material. Encoding a call as an operation does not automatically provide trustworthy effects, dependency rules or a cost model.

## 4. Distinguish a separate MLIR artifact example

The LLVM Colombia workshop slides, *Compiling Agentic AI Programs for Dataflow Execution*, describe an AIS DSL/dialect and serialize an `ExecutionDag v3`. Its slide 14 is useful for following a representation into a runtime artifact. This is separate work, not Stanford/Gimlet's implementation.

Its prompt-merging illustration changes interaction structure; it does not demonstrate semantic equivalence. Quality-aware optimization and production-data testing are listed as future work. Some illustrated SSA examples are design sketches rather than executable fixtures. [Official slides, pp.13–15](https://llvm.org/devmtg/2026-01/slides/compiling-agentic-ai-dataflow-mlir.pdf)

## 5. Keep the two uses of MLIR apart

An agent-level operation can represent a model invocation or a tool dependency. Tensor/device IR represents arithmetic, memory and kernel execution inside an implementation. Both can participate in one stack, but optimizing the former does not itself optimize every tensor kernel beneath it.

The Stanford/Gimlet evaluation combines empirical inputs with modeling and explicitly calls its results preliminary. That qualification matters when discussing a deployable compiler. [Original paper](https://arxiv.org/abs/2507.19635v1)

Further reading: [existing review](../../../papers/Agentic%20Heterogeneous%20Systems.md), [LLVM Colombia review](../../../research/Agentic%20MLIR%20-%20LLVM%20Colombia.md).
