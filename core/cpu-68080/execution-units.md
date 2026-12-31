---
title: 68080 execution units, instruction groups and pipes
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, measured]
measured_on: "Core 13083"
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, superscalar, groups, pairing, pipes, pipeline, ea-unit, alu, branches, decoders]
related:
  - core/cpu-68080/decoder/index.md
  - core/cpu-68080/branches-and-prediction.md
  - core/cpu-68080/prm/instruction-fusing.md
  - core/pitfalls/alu-to-ea-bubble.md
  - core/best-practices/independent-instruction-groups.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods (core/cpu-68080/decoder/index.md)"
  - "Gunnar (core developer), on the decoder sheet: the cpu-decoder is leading for the 2nd pipe, 2026-12-02 (relayed by WDrijver)"
  - "Cycle and result tests on a V4 UniCorn, core 13083, cycle counter CCC, 2026-12-31"
---

## Summary

The 68080 runs instructions in groups: 1 to 6 instructions, at most 16 bytes,
in the same cycle (G). The EA units own the address registers, the ALUs own the
data registers, and most branches are done early in the pipeline.

## Details

### Instruction groups (G, coding guidelines)

- A core has 2 or 3 decoders enabled, so it does up to 2 or 3 operations per
  cycle. Two instructions can also fuse into one operation. The peak is 6
  instructions per cycle.
- A group is at most 16 bytes long. A BANK prefix counts: it adds 2 bytes to its
  instruction.
- The instructions of a group are fully independent, or they form a valid fusing
  pair ([instruction-fusing.md](prm/instruction-fusing.md)).

### Which instruction can run in the second pipe

The [decoder sheet](decoder/index.md) says it for every opcode form, in the
column "2nd/3rd pipe". It is leading (G, 2026-12-02). In short:

| Second pipe | First pipe only |
|---|---|
| MOVE, MOVEA, MOVEQ, MOVS, MOVZ, LEA, PEA, CLR, TST, EXT, SWAP | MOVEM, MOVE16, CLR8, CLR16 |
| ADD, SUB, AND, OR, EOR, CMP and their immediate forms, the shifts | ADDX, SUBX, NEGX, the bit field instructions |
| BRA, JMP, DBF | BSR, JSR, RTS, Bcc, the other DBcc forms |
| | MUL, DIV |

Look up the exact form before you count on it.

### Measured pairs (M)

| In one cycle | Not in one cycle |
|---|---|
| Two simple integer instructions on data registers, also ADDX or SUBX with ADD | Two ADDX |
| BFEXTU with ADD | Two bit field instructions; BFINS takes 3 cycles |
| A load or a store with an ALU instruction | Two memory accesses (see below) |
| `add.l (a0),d1` with an ALU instruction | `add.l d1,(a0)`: 2 cycles; `move.l (a0),(a1)`: 3 cycles |
| LEA with ADD, two LEA, or ADDQ and SUBQ on address registers | MULS.L: 3 cycles with nothing beside it |

The core developer's guideline is leading: the data cache does one read and one write
per cycle (G). In our own test sequence, a loop with `move.l (a0),d1` and
`move.l d2,(a1)`, the pair took 2 cycles (M). That is a measurement of this sequence
only, not a correction of the guideline.

An instruction can also run with one that uses its result: `add.l d0,d1` with
`add.l d1,d3`, and `move.l d0,d1` with `add.l d2,d1`.

### The pipeline, simplified (G, coding guidelines)

About 10 stages:

1. Instruction cache and branch target cache, with branch prediction.
2. Decoders.
3. EA units: compute the address of the memory access.
4. Data cache: 1 read per cycle, up to 16 bytes.
5. ALUs.
6. Write back to a register, the data cache and memory.

The EA units come before the ALUs. That is why an address that depends on an ALU
result or on a load has to wait ([alu-to-ea-bubble.md](../pitfalls/alu-to-ea-bubble.md)),
and why the result of a load can go straight into an ALU operation.

### The units (G)

| Unit | Owns | Executes | Inputs | Writes |
|---|---|---|---|---|
| Branch path, early in the pipeline | | `bra`, `bsr`, `dbra`, `jsr $abs`, `jsr d16(pc)`, `jmp $abs`, `jmp d16(pc)`, `rts`, `rtd` | | The program counter |
| EA units | Address registers | `lea (ea),An`, `adda.w #imm,An`, `suba.l An/Dn,An`, `addq #n,An`, `subq #n,An`, `movea #imm,An`, the updates of `(An)+` and `-(An)` | An, Dn, `#imm` | An, and the address of the memory access |
| ALUs | Data registers | Most other instructions | Registers, `#imm`, memory | Dn or memory |

- The design is three ALUs that read 6 registers and write 3 in each cycle (G,
  2026-12-26).
- The core does some EA updates for free each cycle: `(An)+` and `-(An)` cost
  nothing extra and are short.
- `jmp (An)` and other calculated targets go through the EA unit and take over
  4 cycles ([branches-and-prediction.md](branches-and-prediction.md)).
- The data cache does one read and one write per cycle. So keep work variables in
  registers
  ([keep-work-variables-in-registers.md](../best-practices/keep-work-variables-in-registers.md)).

## Differences from AmigaOS / AROS / 68060

- The 68060 has two pipes and other pairing rules. Don't reuse its tables.

## Do / Don't

- DO keep pointers and indexes in address registers, and work variables and loop
  counters in data registers (G).
- DO update pointers with `(An)+`, `addq`, `adda` or `lea`.
- DO look up the second pipe in the decoder sheet, not in the PRM.
- DON'T plan for two data reads in one cycle.
