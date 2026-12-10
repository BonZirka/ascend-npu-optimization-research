# Groq TSP - Instruction operands and source gaps

Status: partial source inventory, checked 2026-12-10. No complete ISA, configuration-register or assembler reference was obtained.

[Original Table I](../output/groq-tsp-overview/index.html#core-isas) · [Documented configuration controls](../output/groq-tsp-overview/index.html#isa-operands) · [Operand notes](../output/groq-tsp-overview/index.html#isa-operand-coverage)

## Instruction names and operands

The main HTML reproduces the original Table I from **Think Fast**, printed p.149 / PDF p.5. The source is archived at [[attachments/papers/Groq-TSP-ISCA-2020.pdf]]. This table is a summary, not a complete instruction-format specification.

| Source | Explicitly documented information | Unknown |
| --- | --- | --- |
| 2020 Table I / §III-A | `NOP N`: delay; `Repeat n,d`: count and spacing. The repeated-NOP count has a 16-bit field. | Complete encodings and all argument restrictions. |
| 2020 §III-A3 | `Ifetch` has a stream operand carrying instruction text. | Complete assembler syntax and modifiers. |
| 2020 Table I / §III-B | `Read a,s`, `Write a,s`; `Gather s,map`, `Scatter s,map`. The latter use stream-supplied addresses. | Complete grammar and selectors. |
| 2020 §I-B / §III-B | Instructions specify a first-hop east/west direction; the memory bank bit is exposed to the compiler. | Exact bit fields and assembler notation for these selections. |
| 2020 §III-C | VXM names include `add_sat`, `add_mod`, `mul_sat`, `mul_mod`. | Complete operand signatures, stream selectors and numeric-mode controls. |
| 2020 Table I / §III-D | `LW` stages weights; `IW` installs weights; `ABC` coordinates activations; `ACC` accumulates results. | Complete arguments, selectors and encodings. |
| 2020 Table I / §III-E | SXM operation names and partial operand notation. | Complete mapping, stream-selection and configuration interfaces. |
| 2020 Table I | `Deskew`, `Send`, `Receive` names and effects. | Complete argument lists. A bare name in the table does not establish zero operands. |

## Configuration information explicitly described

| Control | Source states | Unknown |
| --- | --- | --- |
| `Config` | Configures low-power mode: 2020 Table I. | Complete parameters and encoding; relationship to SetVL. |
| `Countdown d`, `Step a`, `Iterations n` | Set cycle interval, address stride and address-generation loop bounds: Hot Chips 2022, slide 25. | Complete encoding and register interface. |
| `SetVL(n)` | The ISA patent describes up to `n × 16` valid elements and instruction-pipeline gating of unused superlanes. | Encoding, SDK emitter and support in specific shipped products. |
| `Permute map` | A programmed bijection remaps 320 lanes: 2020 §III-E. | Map storage/loading and whether there is a separate configuration operation. |

This inventory does not use stored weights, instruction-queue contents or compiler placement decisions as substitutes for a documented configuration interface. The sources do not provide a complete instruction-versus-configuration specification for every block.

## Send and Receive

[US20240037064A1](https://patents.google.com/patent/US20240037064A1/en), **Chip-to-Chip Communication**, describes a MEM read supplying stream data toward the sender's switching region, Send on a C2C slice representing a physical port, and Receive taking a vector from the channel.

The complete stream/port selectors, receive-placement fields and their encodings remain **unknown**. This passage does not establish whether those choices are explicit operands, prior configuration or instruction placement. No reconstructed signatures or register layouts are provided here.

## Sources and search limits

- [Think Fast, ISCA 2020](https://doi.org/10.1109/ISCA45697.2020.00023): Table I and §§I-B, III-A–E; archived PDF linked above.
- [Hot Chips 2022, slide 25](https://hc34.hotchips.org/assets/program/conference/day2/Machine%20Learning/HotChips34%20-%20Groq%20-%20Abts%20-%20final.pdf): memory address-generation controls, kept separate from the 2020 table.
- [ISA patent US20240037064A1](https://patents.google.com/patent/US20240037064A1/en): **Vector Processor and Scalable Vectors**, **Instruction Format**, **Chip-to-Chip Communication**. Patent embodiments are not assumed to describe every product or SDK version.
- [Official GroqFlow README](https://github.com/groq/groqflow/blob/main/README.md): identifies developer/runtime packages and a support-portal documentation route; not an ISA manual. The portal link redirected to a contact page when checked.
- [Third-party-hosted GroqAPI examples](https://github.com/miniskar/GroqAPI): inspected C2C examples and the multichip tutorial. They use higher-level collectives; the inspected archive contained no raw Send/Receive instruction definitions, `.aa` files or SDK implementation. This is not a verified current vendor release.

The example notebooks refer to a **Groq API Reference Guide**. That guide and an authoritative instruction/assembler definition were not obtained in the public-source search. Their unavailable details remain unresolved.
