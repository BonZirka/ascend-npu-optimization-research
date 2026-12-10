# Groq TSP - Instruction operands and source gaps

Status: partial public-source inventory, investigated 2026-12-10. This is not a complete ISA or assembler manual.

[Original instruction table in the walkthrough](../output/groq-tsp-overview/index.html#core-isas) · [Operand coverage in the main walkthrough](../output/groq-tsp-overview/index.html#isa-operands)

## What the 2020 table establishes

The main walkthrough now reproduces **Table I from Think Fast**, printed p.149 / PDF p.5, as an attributed source image. Names, capitalization, operand notation and descriptions are preserved. The original article is archived at [[attachments/papers/Groq-TSP-ISCA-2020.pdf]].

The table is a summary, not a complete set of assembly signatures. In particular, its bare `Send` and `Receive` entries do **not** establish that either instruction has zero operands. The same issue affects entries such as `Ifetch`, whose stream operand is explicitly described elsewhere in the paper.

## Verified information and remaining gaps

| Instruction or group | Publicly stated arguments or inputs | What remains open |
| --- | --- | --- |
| `NOP N` | Delay count `N`; §III-A describes a 16-bit repeated-NOP count. | Full machine encoding and all restrictions. |
| `Repeat n,d` | Count `n` and cycle interval `d`. | Field ranges and encoding. |
| `Ifetch` | §III-A3 states that it has one stream operand carrying instruction text. | Exact assembler grammar and modifiers. `Ifetch s` would be an explanatory reconstruction, not a quoted signature. |
| `Sync`, `Notify`, `Config` | Effects are described. | Complete argument lists are not given by the table. |
| `Read a,s`, `Write a,s` | Address `a` and stream `s`. | Other selectors/modifiers and how physical resources and direction are expressed in assembly. |
| `Gather s,map`, `Scatter s,map` | Data stream and stream-supplied address map. | Complete syntax, modifiers and encodings. |
| VXM | Unary/binary operations, conversions and named functions. §III-C names `add_sat`, `add_mod`, `mul_sat`, `mul_mod`. | Complete per-operation operand signatures, source/result stream selectors, types and modes. |
| `LW`, `IW`, `ABC`, `ACC` | Weight streams/buffers, activations and accumulation are described. | Complete selectors, modes and assembly signatures. |
| SXM | Table notation includes shift direction/distance, `map`, `stream` and `sg16`. | Complete stream arguments, mapping representation and assembly grammar. |
| `Deskew`, `Send`, `Receive` | Names and effects; additional C2C behavior in the patent below. | Full operand lists and encodings. |

The [2022 Hot Chips overview](https://hc34.hotchips.org/assets/program/conference/day2/Machine%20Learning/HotChips34%20-%20Groq%20-%20Abts%20-%20final.pdf), slide 25, adds `Countdown d`, `Step a` and `Iterations n` for memory address generation. These should not be silently added to a purported verbatim 2020 table.

## Send and Receive: what we can say

[US20240037064A1 — Instruction format and instruction set architecture for tensor streaming processor](https://patents.google.com/patent/US20240037064A1/en), under **Chip-to-Chip Communication**, describes:

- A MEM read supplies a stream toward the sender's switching/C2C region.
- Send executes on a C2C slice representing a physical port.
- Receive pulls a vector from the channel after the link's fixed delay.

That explains the data path and identifies a resource associated with the port. It does not establish whether a port number is an encoded operand, selected by instruction placement, or represented elsewhere in the programming interface. The inspected passage does not give exact stream-selection or destination-placement syntax either.

Consequently, signatures such as `Send(stream, port)` and `Receive(port, address)` would be guesses. Do not put them in the walkthrough as actual Groq assembly. The patent's general Instruction Format section is also not a complete bit-field specification for every instruction.

## Public software and documentation leads

- [Official GroqFlow README](https://github.com/groq/groqflow/blob/main/README.md): identifies `groq-devtools` and `groq-runtime`; directs SDK installation/documentation through the support portal. It does not itself provide an ISA manual. The support link redirected to a contact page when checked.
- [Public GroqAPI example mirror](https://github.com/miniskar/GroqAPI): inspected its C2C examples and [multichip tutorial](https://github.com/miniskar/GroqAPI/blob/main/gapi/tutorials/8_multichip.ipynb). It uses higher-level collectives such as `g.c2c_broadcast(result_mt, devices=[g.device(1)], time=0)`. These are API call arguments, not the operands of a single machine Send instruction. The archive contained no `.aa` assembly files or SDK implementation. This is a third-party-hosted copy, not a verified current vendor release; the repository includes a Groq software license.
- [ALCF hardware/SDK overview](https://docs.alcf.anl.gov/ai-testbed/groq/): useful orientation to the compiler, API and tools; not a per-instruction operand reference.

The next decisive source would be the **Groq API Reference Guide** mentioned by the example notebooks, documentation for the Instruction API / Alan assembler, or an authorized SDK installation exposing instruction definitions and generated `.aa` output. None was obtained during this public-source search. SDK Python arguments, assembly syntax and hardware encoding must be recorded separately if such material becomes available.


## Who sets the choices not written in the summary?

The [main HTML explanation](../output/groq-tsp-overview/index.html#isa-operands) now distinguishes four carriers of information: instruction fields, resource placement, earlier hardware state and timing. Examples grounded in the sources are a slice's ICU instruction sequence, producer/consumer stream scheduling, LW/IW weight installation, and the ISA patent's SetVL configuration. The 2020 paper's explicit east/west direction is also a counterexample to treating every omitted table argument as implicit.

The patent's **Vector Processor and Scalable Vectors** section states `SetVL(n)` semantics of `n × 16` valid elements and gating of unused superlanes. It does not establish a complete encoding, the SDK layer inserting the instruction or universal support across products. C2C resource placement is documented, while complete Send/Receive stream and port selector syntax remains unknown.

For each unresolved choice, trace: **who chooses it → which instruction or configuration carries it → where hardware decodes or stores it → when it takes effect**. Do not turn these known examples into an assumed complete operand model.


### Presentation of the distinction

The main walkthrough now uses a static per-block map: **instruction / parameters → configurable or retained state → fixed structure**. Configuration instructions are still instructions; for example, SetVL is the operation and active-superlane state is what it changes. Stored weights are retained operand data, rather than a reconfiguration of the physical matrix circuit. Public notation is not promoted to a full bit-field specification, and unknown VXM/SXM/C2C selectors remain unknown.
