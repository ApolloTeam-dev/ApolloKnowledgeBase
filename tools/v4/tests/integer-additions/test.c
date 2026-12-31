/* integer-additions: every instruction form that the 68080 adds to the
 * 68000 integer set (core/cpu-68080/prm/integer/), once on known data, and
 * BANK in front of ordinary instructions. Run it again on every new core.
 *
 * Each case runs twice, with all condition codes 0 and 1, and its result is
 * written as a string: the XNZVC bits (- = not changed), then everything that
 * changed: registers, memory (+offset from a2), pointers. The string is
 * compared with the expected one; a case without one is only shown.
 *
 * Data: dn = pattern below; a2 = mem + 64, a0 = mem + 256, a3 = mem + 128
 * (bytes with zeros and $F18F words, for the masked moves). The words are
 * written out, because the assemblers don't know all forms. */
#include "../akbtest.h"
#include "runcode.h"

static const u16 words[] = {
    0x0E12, 0x1014, 0x0E12, 0x3094, 0x0E02, 0x31D4, 0x0E5A, 0x1014, 0x0E42, 0x31D4,
    0x0E12, 0x1814, 0x0E52, 0x3894, 0x0E1A, 0x1814, 0x0E12, 0x1016, 0x0E12, 0x3096,
    0x0E02, 0x31D6, 0x0E5A, 0x1016, 0x0E42, 0x31D6, 0x0E12, 0x1816, 0x0E52, 0x3896,
    0x0E1A, 0x1816, 0x0E52, 0x1010, 0x0E92, 0x1010, 0x0E82, 0x31D0, 0x0E42, 0x31D0,
    0x0E92, 0x3890, 0x0E52, 0x3890, 0x0E92, 0xB010, 0x0E52, 0x1813, 0x0E52, 0x1013,
    0x0E52, 0x3893, 0x0E52, 0x3093, 0x0E42, 0x31D3, 0x0E12, 0x1402, 0x0E12, 0x3CB2,
    0x0E52, 0x1402, 0x0E52, 0x3CB2, 0x0E92, 0x1402, 0x0E92, 0x3CB2, 0x0E9A, 0x34B2,
    0x0E92, 0x140B, 0x0E10, 0x081E, 0x0E1A, 0x081E, 0x0E22, 0x081E, 0x0E2A, 0x081E,
    0x0008, 0x0E50, 0x081E, 0x0E5A, 0x081E, 0x0E62, 0x081E, 0x0E6A, 0x081E, 0x0008,
    0x0ED2, 0x4410, 0x0EDA, 0x4418, 0x0EE2, 0x4420, 0x0EEA, 0x4428, 0x0008, 0x0010,
    0x0ED2, 0x5410, 0x0EDA, 0x5418, 0x0EE2, 0x5420, 0x0EEA, 0x5428, 0x0008, 0x0010,
    0xF622, 0x8000, 0x0ED3, 0xC410, 0x0ED3, 0xD410, 0x0EDB, 0xC418, 0x7200, 0x04D2,
    0x0C10, 0x7205, 0x04D2, 0x0C10, 0x720F, 0x04D2, 0x0C10, 0x7210, 0x04D2, 0x0C10,
    0x7214, 0x04D2, 0x0C10, 0x7205, 0x0E01, 0x3096, 0x04D2, 0x9C10, 0x7205, 0x0AD3,
    0x0C10, 0x7205, 0x0CD3, 0x0C10, 0x720F, 0x0AD3, 0x0C10, 0x720F, 0x0CD3, 0x0C10,
    0x06C0, 0x8001, 0x06D2, 0x8001, 0x4E00, 0x8001, 0x303D, 0x8001, 0x4E00, 0x8001,
    0x303D, 0x8123, 0x34BD, 0x8123, 0x367D, 0x8123, 0x4BC1, 0x4DC1, 0x4352, 0x47C9,
    0x4352, 0x5009, 0x47C9, 0x4352, 0x5309, 0x47C9, 0x4352, 0xC181, 0x4352, 0x1240,
    0x47C9, 0x4352, 0x1252, 0x47C9, 0x4352, 0x1009, 0x6003, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7200, 0x6703, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7201,
    0x6703, 0x7266, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x6103, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x265F, 0x6003, 0x7266, 0x6000, 0x0080, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x60FD,
    0x203C, 0x0001, 0x0002, 0x7200, 0x5281, 0x51C8, 0xFFFD, 0x203C, 0x0001, 0x0002,
    0x7200, 0x5281, 0x57C8, 0xFFFD, 0x710A, 0x263C, 0x0001, 0x0002, 0x7200, 0x5281,
    0x710A, 0x51CB, 0xFFFB, 0x7106, 0x2602, 0x7106, 0xD682, 0x7106, 0x9682, 0x7106,
    0xC682, 0x7106, 0x8682, 0x7106, 0xB583, 0x7106, 0xB682, 0x7102, 0xD692, 0x710A,
    0xD692, 0x7104, 0xD592, 0x7106, 0xD642, 0x7106, 0xD782, 0x7106, 0x9782, 0x7106,
    0xC702, 0x7106, 0x8702, 0x7106, 0xC543, 0x7106, 0xC742, 0x7104, 0x2482, 0x7102,
    0x2612, 0x7106, 0x1602, 0x710A, 0x7605, 0x7102, 0x7605, 0x710A, 0x5283, 0x710A,
    0x4683, 0x710A, 0x4483, 0x710A, 0x4283, 0x710A, 0x4A83, 0x710A, 0x4843, 0x710A,
    0x48C3, 0x710A, 0x4BC3, 0x710A, 0xE98B, 0x7204, 0x7102, 0xE3AB, 0x710A, 0xE84B,
    0x710A, 0x0683, 0x1234, 0x5678, 0x710A, 0x06C3, 0x8001, 0x710A, 0x363D, 0x8001,
    0x7102, 0x363D, 0x8001, 0x710A, 0x263C, 0x1234, 0x5678, 0x7102, 0x263C, 0x1234,
    0x5678, 0x710A, 0x0C83, 0x0000, 0x0000, 0x710A, 0x0803, 0x0003, 0x7106, 0x05C3,
    0x7106, 0xC6C2, 0x7106, 0xC7C2, 0x7106, 0x86C2, 0x7106, 0xE9C2, 0x3108, 0x7109,
    0xEFC2, 0x3108, 0x710A, 0x57C3, 0x7104, 0x2642, 0x7104, 0xD7C2, 0x7106, 0x4CC2,
    0x36D5, 0x7106, 0x8742, 0x0000, 0x7106, 0x8782, 0x0000, 0x4C02, 0x3980, 0x4C02,
    0x3D9A, 0x4C02, 0x3180, 0x4C02, 0x359A, 0x7105, 0x7407, 0x4C42, 0x3180, 0x7105,
    0x7407, 0x4C42, 0x3193, 0x7105, 0x7407, 0x4C42, 0x3993, 0x7105, 0x7407, 0x4C42,
    0x319A, 0x7105, 0x7407, 0x4C42, 0x399A, 0x7105, 0x7407, 0x710F, 0x7403, 0x4C42,
    0x359A, 0x4C52, 0x3093, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304,
    0x243C, 0x0020, 0x0030, 0x4C01, 0x2430, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A,
    0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C01,
    0x2020, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C,
    0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C01, 0x2C20, 0x4E7A, 0x381C, 0x4E7A,
    0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020,
    0x0030, 0x4C01, 0x2030, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A,
    0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C01, 0x2C30, 0x4E7A,
    0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304,
    0x243C, 0x0020, 0x0030, 0x4C01, 0x2434, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A,
    0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C01,
    0x243C, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C,
    0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C01, 0xA020, 0x4E7A, 0x381C, 0x4E7A,
    0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020,
    0x0030, 0x4C01, 0x2031, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A,
    0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C01, 0x2020, 0x4C01,
    0x2020, 0x4E7A, 0x381C, 0x4E7A, 0x481C, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C,
    0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C12, 0x2020, 0x4E7A, 0x381C, 0x4E7A,
    0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020,
    0x0030, 0x4C02, 0x31A0, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4CC0, 0x16D5, 0x4CC0,
    0x1053, 0x4CC0, 0x1977, 0x207C, 0x0011, 0x2233, 0x4CC8, 0x16D5, 0x007C, 0x0800,
    0x40C1, 0x027C, 0xF7FF, 0x40C0,
};

static const struct { const char *name; u16 first, n; const char *want; } cases[] = {
    { "movs.b (a2),d1", 0, 2, "" },
    { "movs.b (a2),d19", 2, 2, "" },
    { "movs.b d10,d27", 4, 2, "" },
    { "movs.w (a2)+,d1", 6, 2, "" },
    { "movs.w d10,d27", 8, 2, "" },
    { "movs.b d1,(a2)", 10, 2, "" },
    { "movs.w d19,(a2)", 12, 2, "" },
    { "movs.b d1,(a2)+", 14, 2, "" },
    { "movz.b (a2),d1", 16, 2, "" },
    { "movz.b (a2),d19", 18, 2, "" },
    { "movz.b d10,d27", 20, 2, "" },
    { "movz.w (a2)+,d1", 22, 2, "" },
    { "movz.w d10,d27", 24, 2, "" },
    { "movz.b d1,(a2)", 26, 2, "" },
    { "movz.w d19,(a2)", 28, 2, "" },
    { "movz.b d1,(a2)+", 30, 2, "" },
    { "movex.w (a2),d1", 32, 2, "" },
    { "movex.l (a2),d1", 34, 2, "" },
    { "movex.l d10,d27", 36, 2, "" },
    { "movex.w d10,d27", 38, 2, "" },
    { "movex.l d19,(a2)", 40, 2, "" },
    { "movex.w d19,(a2)", 42, 2, "" },
    { "movex.l (a2),a3", 44, 2, "" },
    { "moveh d1,(a2)", 46, 2, "" },
    { "moveh (a2),d1", 48, 2, "" },
    { "moveh d19,(a2)", 50, 2, "" },
    { "moveh (a2),d19", 52, 2, "" },
    { "moveh d10,d27", 54, 2, "" },
    { "move2.b (a2),d1:d2", 56, 2, "" },
    { "move2.b d19:d26,(a2)", 58, 2, "" },
    { "move2.w (a2),d1:d2", 60, 2, "" },
    { "move2.w d19:d26,(a2)", 62, 2, "" },
    { "move2.l (a2),d1:d2", 64, 2, "" },
    { "move2.l d19:d26,(a2)", 66, 2, "" },
    { "move2.l (a2)+,d19:d26", 68, 2, "" },
    { "move2.l (a2),d1:a3", 70, 2, "" },
    { "clr8 (a0)", 72, 2, "" },
    { "clr8 (a2)+", 74, 2, "" },
    { "clr8 -(a2)", 76, 2, "" },
    { "clr8 8(a2)", 78, 3, "" },
    { "clr16 (a0)", 81, 2, "" },
    { "clr16 (a2)+", 83, 2, "" },
    { "clr16 -(a2)", 85, 2, "" },
    { "clr16 8(a2)", 87, 3, "" },
    { "move8 (a2),(a0)", 90, 2, "" },
    { "move8 (a2)+,(a0)+", 92, 2, "" },
    { "move8 -(a2),-(a0)", 94, 2, "" },
    { "move8 8(a2),16(a0)", 96, 4, "" },
    { "move16 (a2),(a0)", 100, 2, "" },
    { "move16 (a2)+,(a0)+", 102, 2, "" },
    { "move16 -(a2),-(a0)", 104, 2, "" },
    { "move16 8(a2),16(a0)", 106, 4, "" },
    { "move16 (a2)+,(a0)+ (68040)", 110, 2, "" },
    { "move16.bm (a3),(a0)", 112, 2, "" },
    { "move16.wm (a3),(a0)", 114, 2, "" },
    { "move16.bm (a3)+,(a0)+", 116, 2, "" },
    { "move16c d1=0,(a2),(a0)", 118, 3, "" },
    { "move16c d1=5,(a2),(a0)", 121, 3, "" },
    { "move16c d1=15,(a2),(a0)", 124, 3, "" },
    { "move16c d1=16,(a2),(a0)", 127, 3, "" },
    { "move16c d1=20,(a2),(a0)", 130, 3, "" },
    { "move16c d19=5,(a2),(a0)", 133, 5, "" },
    { "move16c.bm d1=5,(a3),(a0)", 138, 3, "" },
    { "move16c.wm d1=5,(a3),(a0)", 141, 3, "" },
    { "move16c.bm d1=15,(a3),(a0)", 144, 3, "" },
    { "move16c.wm d1=15,(a3),(a0)", 147, 3, "" },
    { "addiw.l #$8001,d0", 150, 2, "" },
    { "addiw.l #$8001,(a2)", 152, 2, "" },
    { "cmpiw.l #$8001,d0", 154, 2, "" },
    { "moviw.l #$8001,d0 cmpiw.l #$8001,d0", 156, 4, "" },
    { "moviw.l #$8123,d0", 160, 2, "" },
    { "moviw.l #$8123,(a2)", 162, 2, "" },
    { "moviw.l #$8123,a3", 164, 2, "" },
    { "extub.l d1", 166, 1, "" },
    { "extuw.l d1", 167, 1, "" },
    { "lea (a2),b1 lea (b1),a3", 168, 2, "" },
    { "... addq.l #8,b1", 170, 3, "" },
    { "... subq.l #1,b1", 173, 3, "" },
    { "... cmp.l b1,d0", 176, 2, "" },
    { "movea.l d0,b1 lea (b1),a3", 178, 3, "" },
    { "movea.l (a2),b1 lea (b1),a3", 181, 3, "" },
    { "lea (a2),b1 move.l b1,d0", 184, 2, "" },
    { "bra.s+ 130", 186, 66, "" },
    { "beq.s+ 130 taken", 252, 67, "" },
    { "beq.s+ 130 not taken", 319, 67, "" },
    { "bsr.s+ 130 movea.l (sp)+,a3", 386, 67, "" },
    { "bra.s+ -132", 453, 67, "" },
    { "dbf.l d0=$10002", 520, 7, "" },
    { "dbeq.l d0=$10002", 527, 7, "" },
    { "bank dbf.l d19=$10002", 534, 9, "" },
    { "bank move.l d10,d19", 543, 2, "" },
    { "bank add.l d10,d19", 545, 2, "" },
    { "bank sub.l d10,d19", 547, 2, "" },
    { "bank and.l d10,d19", 549, 2, "" },
    { "bank or.l d10,d19", 551, 2, "" },
    { "bank eor.l d10,d19", 553, 2, "" },
    { "bank cmp.l d10,d19", 555, 2, "" },
    { "bank add.l (a2),d19", 557, 2, "" },
    { "bank add.l (a2),d19 AA=BB", 559, 2, "" },
    { "bank add.l d10,(a2)", 561, 2, "" },
    { "bank add.w d10,d19", 563, 2, "" },
    { "bank addx.l d10,d19", 565, 2, "" },
    { "bank subx.l d10,d19", 567, 2, "" },
    { "bank abcd d10,d19", 569, 2, "" },
    { "bank sbcd d10,d19", 571, 2, "" },
    { "bank exg d10,d19", 573, 2, "" },
    { "bank exg d19,d10", 575, 2, "" },
    { "bank move.l d10,(a2)", 577, 2, "" },
    { "bank move.l (a2),d19", 579, 2, "" },
    { "bank move.b d10,d19", 581, 2, "" },
    { "bank moveq #5,d19", 583, 2, "" },
    { "bank moveq #5,d19 AA=0", 585, 2, "" },
    { "bank addq.l #1,d19", 587, 2, "" },
    { "bank not.l d19", 589, 2, "" },
    { "bank neg.l d19", 591, 2, "" },
    { "bank clr.l d19", 593, 2, "" },
    { "bank tst.l d19", 595, 2, "" },
    { "bank swap d19", 597, 2, "" },
    { "bank ext.l d19", 599, 2, "" },
    { "bank extub.l d19", 601, 2, "" },
    { "bank lsl.l #4,d19", 603, 2, "" },
    { "bank lsl.l d1,d19", 605, 3, "" },
    { "bank lsr.w #4,d19", 608, 2, "" },
    { "bank addi.l #$12345678,d19", 610, 4, "" },
    { "bank addiw.l #$8001,d19", 614, 3, "" },
    { "bank moviw.l #$8001,d19", 617, 3, "" },
    { "bank moviw.l #$8001,d19 AA=0", 620, 3, "" },
    { "bank move.l #$12345678,d19", 623, 4, "" },
    { "bank move.l #$12345678,d19 AA=0", 627, 4, "" },
    { "bank cmpi.l #0,d19", 631, 4, "" },
    { "bank btst #3,d19", 635, 3, "" },
    { "bank bset d10,d19", 638, 2, "" },
    { "bank mulu.w d10,d19", 640, 2, "" },
    { "bank muls.w d10,d19", 642, 2, "" },
    { "bank divu.w d10,d19", 644, 2, "" },
    { "bank bfextu d10{4:8},d19", 646, 3, "" },
    { "bank bfins d19,d10{4:8}", 649, 3, "" },
    { "bank seq d19", 652, 2, "" },
    { "bank movea.l d10,a3", 654, 2, "" },
    { "bank adda.l d10,a3", 656, 2, "" },
    { "bank perm #@3325,d10,d19", 658, 3, "" },
    { "bank pack d10,d19,#0", 661, 3, "" },
    { "bank unpk d10,d19,#0", 664, 3, "" },
    { "muls.l d10,d19", 667, 2, "" },
    { "muls.l d10,d26:d19", 669, 2, "" },
    { "mulu.l d10,d19", 671, 2, "" },
    { "mulu.l d10,d26:d19", 673, 2, "" },
    { "divu.l d10=7,d19 (Dr=0)", 675, 4, "" },
    { "divu.l d10=7,d19 (Dr=19)", 679, 4, "" },
    { "divs.l d10=7,d19 (Dr=19)", 683, 4, "" },
    { "divul.l d10=7,d26:d19", 687, 4, "" },
    { "divsl.l d10=7,d26:d19", 691, 4, "" },
    { "divu.l d10=7,d26=3:d19 64/32", 695, 6, "" },
    { "divu.l (a2),d19", 701, 2, "" },
    { "mac masac d1,d2", 703, 16, "" },
    { "mac maac acc0 d1,d2", 719, 16, "" },
    { "mac msac acc0 d1,d2", 735, 16, "" },
    { "mac maaac d1,d2", 751, 16, "" },
    { "mac mssac d1,d2", 767, 16, "" },
    { "mac masac << d1,d2", 783, 16, "" },
    { "mac masac >> d1,d2", 799, 16, "" },
    { "mac maac.w (bit 15) d1,d2", 815, 16, "" },
    { "mac maac acc1 (AcA=AcB=1) d1,d2", 831, 16, "" },
    { "mac maac twice, acc0 read twice", 847, 18, "" },
    { "mac maac (a2),d2", 865, 16, "" },
    { "mac maac d10,d19", 881, 16, "" },
    { "perm #@3325,d0,d1", 897, 2, "" },
    { "perm #@0123,d0,d1", 899, 2, "" },
    { "perm #@4567,d0,d1", 901, 2, "" },
    { "perm #@3325,a0=$00112233,d1", 903, 5, "" },
    { "ori #$800,sr move sr,d1 andi #$F7FF,sr move sr,d0", 908, 6, "" },
};
#define NCASES (sizeof cases / sizeof cases[0])

static const u8 masked[16] = { 0x00, 0x11, 0x00, 0x22, 0xF1, 0x8F, 0x33, 0x44,
                               0x00, 0x00, 0x55, 0xF1, 0x8F, 0x66, 0xF1, 0x8F };
static u8 before[512];
static u32 d0[32];

static void start(u32 ccr)
{
    u32 i;

    ncode = 0;
    for (i = 0; i < 512; i++) before[i] = (u8)(0x35 * (i - 64) + 0x8B);
    memcpy(before + 128, masked, 16);
    memcpy(mem, before, 512);
    for (i = 0; i < 32; i++) d0[i] = 0x9A8B7C6D + i * 0x11213141;
    memcpy(mem + 512, d0, 128);
    W(0x45EA); W(512); W(0xFE52); W(0x0F02);        /* dataldm (a2),d0-d31 */
    W(0x45EA); W((u32)-448);                        /* a2 = mem + 64 */
    W(0x41EA); W(192);                              /* lea 192(a2),a0 */
    W(0x47EA); W(64);                               /* lea 64(a2),a3 */
    W(0x44FC); W(ccr);                              /* move #ccr,ccr */
}

static u32 finish(void)
{
    W(0x42E9); W(132);                              /* move ccr,132(a1) */
    W(0xFE51); W(0x0F00);                           /* datastm d0-d31,(a1) */
    W(0x234A); W(128);                              /* move.l a2,128(a1) */
    W(0x2348); W(136); W(0x234B); W(140);           /* move.l a0/a3 */
    return run();
}

static char *pointer(char *s, const char *name, u32 got, u32 was)
{
    if (got == was) return s;
    if (got - (u32)code < sizeof code)
        return s + sprintf(s, " %s=code+%lu", name, got - (u32)code);
    if (got - (u32)mem < 512)
        return s + sprintf(s, " %s%+ld", name, (long)(got - was));
    return s + sprintf(s, " %s=%08lX", name, got);
}

/* Everything that changed, except the condition codes. */
static char *changes(char *s)
{
    u32a *o = (u32a *)out;
    int i, j;

    for (i = 0; i < 32; i++)
        if (o[i] != d0[i]) s += sprintf(s, " d%d=%08lX", i, (u32)o[i]);
    s = pointer(s, "a2", o[32], (u32)mem + 64);
    s = pointer(s, "a0", o[34], (u32)mem + 256);
    s = pointer(s, "a3", o[35], (u32)mem + 128);
    for (i = 0; i < 512; i = j + 1) {
        for (j = i; j < 512 && mem[j] != before[j]; j++) ;
        if (j > i) s += sprintf(s, " %+d:%s", i - 64, hex(mem + i, j - i > 64 ? 64 : j - i));
    }
    return s;
}

int main(void)
{
    static char res[2][2000], all[4200];
    u32 i, j, k, t, cc[2];
    char *s;

    AKB_BEGIN("integer-additions");
    akb_machine();
    akb_core();
    for (i = 0; i < NCASES; i++) {
        for (k = 0; k < 2; k++) {
            start(k ? 31 : 0);
            for (j = 0; j < cases[i].n; j++) W(words[cases[i].first + j]);
            t = finish();
            cc[k] = out[133];
            s = res[k];
            *s = 0;
            if (t) sprintf(s, " trap %lu", t);
            else changes(s);
        }
        s = all;
        for (j = 16; j; j >>= 1)
            *s++ = (cc[0] & j) == (cc[1] & j) ? (cc[0] & j ? '1' : '0') : (cc[1] & j ? '-' : '~');
        s += sprintf(s, "%s", res[0]);
        if (strcmp(res[0], res[1])) sprintf(s, " / ccr=1F:%s", res[1]);
        if (!cases[i].want[0]) AKB_INFO("%s => %s", cases[i].name, all);
        else AKB_CHECK(cases[i].name, !strcmp(all, cases[i].want), "got %s want %s", all, cases[i].want);
    }
    /* control registers: read twice, with a short loop in between */
    {
        static const u16 cr[] = { 0x002, 0x808, 0x809, 0x80A, 0x80B, 0x80C, 0x80D, 0x80E, 0x80F,
                                  0x00A, 0x00B, 0x00C, 0x00D, 0x00E };
        for (i = 0; i < sizeof cr / 2; i++) {
            start(0);
            W(0x4E7A); W(0x1000 | cr[i]);           /* movec cr,d1 */
            W(0x7063); W(0x51C8); W(0xFFFE);        /* moveq #99,d0; dbf d0,itself */
            W(0x4E7A); W(0x2000 | cr[i]);           /* movec cr,d2 */
            t = finish();
            AKB_INFO("movec $%03X trap %lu %08lX %08lX", cr[i], t, (u32)((u32a *)out)[1],
                     (u32)((u32a *)out)[2]);
        }
    }
    return AKB_END();
}
