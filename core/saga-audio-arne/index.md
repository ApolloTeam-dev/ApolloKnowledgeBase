---
title: SAGA audio (Arne) overview
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [saga-audio-arne]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [saga, arne, audio, dma]
related:
  - core/saga-registers/arne-channels.md
  - core/saga-registers/arne-dma-and-interrupts.md
  - core/best-practices/prefer-library-calls-for-saga-chips.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md), SAGA part"
  - "Gunnar (core developer, BigGun), Apollo chat, 2026-11-04 (relayed by WDrijver)"
---

## Summary

Arne is the SAGA audio chip: 16 DMA channels that play samples from any memory by
themselves. The CPU never has to mix or copy samples (G).

## Details

### How to play sound (G, coding guidelines)

- Give every sound its own channel: point the DMA at the sample and let it play. A
  sample can be as long as a whole piece of music.
- Formats: 8-bit mono, 16-bit mono, 16-bit stereo.
- Loop mode is for music. In one-shot mode the channel switches itself off at the
  end of the sample: use it for sound effects.
- The DMA enable bits can be read back: they show which channel is free.
- Use 44.1 kHz (period 80) for games (G, 2026-11-04).

### Where to look

| Topic | File |
|---|---|
| Channel registers, sample formats, period | [arne-channels.md](../saga-registers/arne-channels.md) |
| DMA and interrupts of channels 4-15 | [arne-dma-and-interrupts.md](../saga-registers/arne-dma-and-interrupts.md) |
| Library calls | [toolchain/apollolib/](../../toolchain/apollolib/index.md) |

For anything else, tell the user that the knowledge base does not cover it yet.

## Differences from AmigaOS / AROS / 68060

- Paula has 4 channels, 8-bit samples, and plays from Chip RAM only.

## Do / Don't

- DO play all audio with SAGA DMA (G).
- DON'T mix with the CPU, and don't use AHI or SDL mixer (G).
- DON'T invent register addresses or bit meanings.
