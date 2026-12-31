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
 * (bytes with zeros and $F81F words, for the masked moves). The words are
 * written out, because the assemblers don't know all forms. */
#include "../akbtest.h"
#include "runcode.h"

static const u16 words[] = {
    0x0E12, 0x1014, 0x0E12, 0x3094, 0x0E02, 0x31D4, 0x0E5A, 0x1014, 0x0E42, 0x31D4,
    0x0E12, 0x1814, 0x0E52, 0x3894, 0x0E1A, 0x1814, 0x0E12, 0x1016, 0x0E12, 0x3096,
    0x0E02, 0x31D6, 0x0E5A, 0x1016, 0x0E42, 0x31D6, 0x0E12, 0x1816, 0x0E52, 0x3896,
    0x0E1A, 0x1816, 0x0E52, 0x1010, 0x0E92, 0x1010, 0x0E82, 0x31D0, 0x0E42, 0x31D0,
    0x0E92, 0x3890, 0x0E52, 0x3890, 0x0E52, 0x1813, 0x0E52, 0x1013, 0x0E52, 0x3893,
    0x0E52, 0x3093, 0x0E42, 0x31D3, 0x0E12, 0x1402, 0x0E12, 0x3CB2, 0x0E52, 0x1402,
    0x0E52, 0x3CB2, 0x0E92, 0x1402, 0x0E92, 0x3CB2, 0x0E9A, 0x34B2, 0x0E92, 0x140B,
    0x0E10, 0x081E, 0x0E1A, 0x081E, 0x0E22, 0x081E, 0x0E2A, 0x081E, 0x0008, 0x0E50,
    0x081E, 0x0E5A, 0x081E, 0x0E62, 0x081E, 0x0E6A, 0x081E, 0x0008, 0x0ED2, 0x4410,
    0x0EDA, 0x4418, 0x0EE2, 0x4420, 0x0EEA, 0x4410, 0x0008, 0x0ED2, 0x5410, 0x0EDA,
    0x5418, 0x0EE2, 0x5420, 0x0EEA, 0x5410, 0x0008, 0xF622, 0x8000, 0x0ED3, 0xC410,
    0x0ED3, 0xD410, 0x0EDB, 0xC418, 0x7200, 0x04D2, 0x1410, 0x7205, 0x04D2, 0x1410,
    0x720F, 0x04D2, 0x1410, 0x7210, 0x04D2, 0x1410, 0x7214, 0x04D2, 0x1410, 0x7205,
    0x0E01, 0x3096, 0x04D2, 0x3C10, 0x7205, 0x0AD3, 0x1410, 0x7205, 0x0CD3, 0x1410,
    0x720F, 0x0AD3, 0x1410, 0x720F, 0x0CD3, 0x1410, 0x06C0, 0x8001, 0x06D2, 0x8001,
    0x4E00, 0x8001, 0x4E12, 0x8001, 0xA000, 0x303D, 0x8001, 0x4E00, 0x8001, 0x303D,
    0x8123, 0x34BD, 0x8123, 0x367D, 0x8123, 0x4BC1, 0x4DC1, 0x4352, 0x47C9, 0x4352,
    0x5009, 0x47C9, 0x4352, 0x5309, 0x47C9, 0x4352, 0xC181, 0x6003, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7200, 0x6703, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7201, 0x6703, 0x7266, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71,
    0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x4E71, 0x6103, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x265F, 0x6003, 0x7266, 0x6000, 0x0080, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255, 0x7255,
    0x60FD, 0x203C, 0x0001, 0x0002, 0x7200, 0x5281, 0x51C8, 0xFFFD, 0x203C, 0x0001,
    0x0002, 0x7200, 0x5281, 0x57C8, 0xFFFD, 0x710A, 0x263C, 0x0001, 0x0002, 0x7200,
    0x5281, 0x710A, 0x51CB, 0xFFFB, 0x7106, 0x2602, 0x7106, 0xD682, 0x7106, 0x9682,
    0x7106, 0xC682, 0x7106, 0x8682, 0x7106, 0xB583, 0x7106, 0xB682, 0x7102, 0xD692,
    0x710A, 0xD692, 0x7104, 0xD592, 0x7106, 0xD642, 0x7106, 0xD782, 0x7106, 0x9782,
    0x7106, 0xC702, 0x7106, 0x8702, 0x7106, 0xC543, 0x7106, 0xC742, 0x7104, 0x2482,
    0x7102, 0x2612, 0x7106, 0x1602, 0x710A, 0x7605, 0x7102, 0x7605, 0x710A, 0x5283,
    0x710A, 0x4683, 0x710A, 0x4483, 0x710A, 0x4283, 0x710A, 0x4A83, 0x710A, 0x4843,
    0x710A, 0x48C3, 0x710A, 0x4BC3, 0x710A, 0xE98B, 0x7204, 0x7102, 0xE3AB, 0x710A,
    0xE84B, 0x710A, 0x0683, 0x1234, 0x5678, 0x710A, 0x06C3, 0x8001, 0x710A, 0x363D,
    0x8001, 0x7102, 0x363D, 0x8001, 0x710A, 0x263C, 0x1234, 0x5678, 0x7102, 0x263C,
    0x1234, 0x5678, 0x710A, 0x0C83, 0x0000, 0x0000, 0x710A, 0x0803, 0x0003, 0x7106,
    0x05C3, 0x7106, 0xC6C2, 0x7106, 0xC7C2, 0x7106, 0x86C2, 0x7106, 0xE9C2, 0x3108,
    0x7109, 0xEFC2, 0x3108, 0x710A, 0x57C3, 0x7104, 0x2642, 0x7104, 0xD7C2, 0x7106,
    0x4CC2, 0x36D5, 0x7106, 0x8742, 0x0000, 0x7106, 0x8782, 0x0000, 0x4752, 0x7104,
    0x2642, 0x41CB, 0x4752, 0x7108, 0x2642, 0x41CB, 0x4752, 0x710C, 0x2642, 0x41CB,
    0x4752, 0x7105, 0x2642, 0x41CB, 0x4752, 0x7101, 0x2642, 0x41CB, 0x4752, 0x4E71,
    0x2642, 0x41CB, 0x4752, 0x7104, 0x3642, 0x41CB, 0x4752, 0x7108, 0x3642, 0x41CB,
    0x4752, 0x710C, 0x3642, 0x41CB, 0x4752, 0x7105, 0x3642, 0x41CB, 0x4752, 0x7101,
    0x3642, 0x41CB, 0x4752, 0x4E71, 0x3642, 0x41CB, 0x4752, 0x7104, 0xD7C2, 0x41CB,
    0x4752, 0x7108, 0xD7C2, 0x41CB, 0x4752, 0x710C, 0xD7C2, 0x41CB, 0x4752, 0x7105,
    0xD7C2, 0x41CB, 0x4752, 0x7101, 0xD7C2, 0x41CB, 0x4752, 0x4E71, 0xD7C2, 0x41CB,
    0x4752, 0x7104, 0xD6C2, 0x41CB, 0x4752, 0x7108, 0xD6C2, 0x41CB, 0x4752, 0x710C,
    0xD6C2, 0x41CB, 0x4752, 0x7105, 0xD6C2, 0x41CB, 0x4752, 0x7101, 0xD6C2, 0x41CB,
    0x4752, 0x4E71, 0xD6C2, 0x41CB, 0x4752, 0x7104, 0x97C2, 0x41CB, 0x4752, 0x7108,
    0x97C2, 0x41CB, 0x4752, 0x710C, 0x97C2, 0x41CB, 0x4752, 0x7105, 0x97C2, 0x41CB,
    0x4752, 0x7101, 0x97C2, 0x41CB, 0x4752, 0x4E71, 0x97C2, 0x41CB, 0x4752, 0x7104,
    0xB7C2, 0x41CB, 0x4752, 0x7108, 0xB7C2, 0x41CB, 0x4752, 0x710C, 0xB7C2, 0x41CB,
    0x4752, 0x7105, 0xB7C2, 0x41CB, 0x4752, 0x7101, 0xB7C2, 0x41CB, 0x4752, 0x4E71,
    0xB7C2, 0x41CB, 0x4752, 0x7104, 0xD682, 0x41CB, 0x4752, 0x7108, 0xD682, 0x41CB,
    0x4752, 0x710C, 0xD682, 0x41CB, 0x4752, 0x7105, 0xD682, 0x41CB, 0x4752, 0x7101,
    0xD682, 0x41CB, 0x4752, 0x4E71, 0xD682, 0x41CB, 0x4752, 0x7104, 0x2602, 0x41CB,
    0x4752, 0x7108, 0x2602, 0x41CB, 0x4752, 0x710C, 0x2602, 0x41CB, 0x4752, 0x7105,
    0x2602, 0x41CB, 0x4752, 0x7101, 0x2602, 0x41CB, 0x4752, 0x4E71, 0x2602, 0x41CB,
    0x4C02, 0x3980, 0x4C02, 0x3D9A, 0x4C02, 0x3180, 0x4C02, 0x359A, 0x7105, 0x7407,
    0x4C42, 0x3180, 0x7105, 0x7407, 0x4C42, 0x3193, 0x7105, 0x7407, 0x4C42, 0x3993,
    0x7105, 0x7407, 0x4C42, 0x319A, 0x7105, 0x7407, 0x4C42, 0x399A, 0x7105, 0x7407,
    0x710F, 0x7403, 0x4C42, 0x359A, 0x4C52, 0x3093, 0x4E7A, 0x381C, 0x4E7A, 0x481D,
    0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C01, 0x2430, 0x4E7A, 0x381C,
    0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C,
    0x0020, 0x0030, 0x4C01, 0x2020, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C,
    0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C01, 0x2C20,
    0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102,
    0x0304, 0x243C, 0x0020, 0x0030, 0x4C01, 0x2030, 0x4E7A, 0x381C, 0x4E7A, 0x481D,
    0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030,
    0x4C01, 0x2C30, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D,
    0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C01, 0x2434, 0x4E7A, 0x381C,
    0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C,
    0x0020, 0x0030, 0x4C01, 0x243C, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C,
    0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C01, 0xA020,
    0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102,
    0x0304, 0x243C, 0x0020, 0x0030, 0x4C01, 0x2031, 0x4E7A, 0x381C, 0x4E7A, 0x481D,
    0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030,
    0x4C01, 0x2020, 0x4C01, 0x2020, 0x4E7A, 0x381C, 0x4E7A, 0x481C, 0x4E7A, 0x381C,
    0x4E7A, 0x481D, 0x223C, 0x0102, 0x0304, 0x243C, 0x0020, 0x0030, 0x4C12, 0x2020,
    0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x4E7A, 0x381C, 0x4E7A, 0x481D, 0x223C, 0x0102,
    0x0304, 0x243C, 0x0020, 0x0030, 0x4C02, 0x31A0, 0x4E7A, 0x381C, 0x4E7A, 0x481D,
    0x4CC0, 0x16D5, 0x4CC0, 0x1053, 0x4CC0, 0x1977, 0x207C, 0x0011, 0x2233, 0x4CC8,
    0x16D5, 0x007C, 0x0800, 0x40C1, 0x027C, 0xF7FF, 0x40C0,
};

static const struct { const char *name; u16 first, n; const char *want; } cases[] = {
    { "movs.b (a2),d1", 0, 2, "-1000 d1=FFFFFF8B" },
    { "movs.b (a2),d19", 2, 2, "-1000 d19=FFFFFF8B" },
    { "movs.b d10,d27", 4, 2, "-1000 d27=FFFFFFF7" },
    { "movs.w (a2)+,d1", 6, 2, "-1000 d1=FFFF8BC0 a2+2" },
    { "movs.w d10,d27", 8, 2, "-0000 d27=000068F7" },
    { "movs.b d1,(a2)", 10, 2, "-1000 +0:FFFFFFAE" },
    { "movs.w d19,(a2)", 12, 2, "-0000 +0:00002440" },
    { "movs.b d1,(a2)+", 14, 2, "-1000 a2+4 +0:FFFFFFAE" },
    { "movz.b (a2),d1", 16, 2, "-0000 d1=0000008B" },
    { "movz.b (a2),d19", 18, 2, "-0000 d19=0000008B" },
    { "movz.b d10,d27", 20, 2, "-0000 d27=000000F7" },
    { "movz.w (a2)+,d1", 22, 2, "-0000 d1=00008BC0 a2+2" },
    { "movz.w d10,d27", 24, 2, "-0000 d27=000068F7" },
    { "movz.b d1,(a2)", 26, 2, "-0000 +0:000000AE" },
    { "movz.w d19,(a2)", 28, 2, "-0000 +0:00002440" },
    { "movz.b d1,(a2)+", 30, 2, "-0000 a2+4 +0:000000AE" },
    { "movex.w (a2),d1", 32, 2, "-1000 d1=ABACC08B" },
    { "movex.l (a2),d1", 34, 2, "-0000 d1=2AF5C08B" },
    { "movex.l d10,d27", 36, 2, "-1000 d27=F768D745" },
    { "movex.w d10,d27", 38, 2, "-1000 d27=690BF768" },
    { "movex.l d19,(a2)", 40, 2, "-0000 +0:402402E0" },
    { "movex.w d19,(a2)", 42, 2, "-0000 +0:4024" },
    { "moveh d1,(a2)", 44, 2, "-1000 +0:ABAC" },
    { "moveh (a2),d1", 46, 2, "-1000 d1=8BC0ADAE" },
    { "moveh d19,(a2)", 48, 2, "-1000 +0:E002" },
    { "moveh (a2),d19", 50, 2, "-1000 d19=8BC02440" },
    { "moveh d10,d27", 52, 2, "-0000 d27=68F7AE48" },
    { "move2.b (a2),d1:d2", 54, 2, "-1000 d1=ABACAD8B d2=BCCDDEC0" },
    { "move2.b d19:d26,(a2)", 56, 2, "-0000 +0:4007" },
    { "move2.w (a2),d1:d2", 58, 2, "-1000 d1=ABAC8BC0 d2=BCCDF52A" },
    { "move2.w d19:d26,(a2)", 60, 2, "-0000 +0:24407D07" },
    { "move2.l (a2),d1:d2", 62, 2, "-0000 d1=8BC0F52A d2=5F94C9FE" },
    { "move2.l d19:d26,(a2)", 64, 2, "-0000 +0:E002244057EA7D07" },
    { "move2.l (a2)+,d19:d26", 66, 2, "-0000 d19=8BC0F52A d26=5F94C9FE a2+8" },
    { "move2.l (a2),d1:a3", 68, 2, "-1000 d1=8BC0F52A a3=5F94C9FE" },
    { "clr8 (a0)", 70, 2, "----- +192:0000000000000000" },
    { "clr8 (a2)+", 72, 2, "----- a2+8 +0:0000000000000000" },
    { "clr8 -(a2)", 74, 2, "----- a2-8 -8:0000000000000000" },
    { "clr8 8(a2)", 76, 3, "----- +8:0000000000000000" },
    { "clr16 (a0)", 79, 2, "----- +192:0000000000000000 0000000000000000" },
    { "clr16 (a2)+", 81, 2, "----- a2+16 +0:0000000000000000 0000000000000000" },
    { "clr16 -(a2)", 83, 2, "----- a2-16 -16:0000000000000000 0000000000000000" },
    { "clr16 8(a2)", 85, 3, "----- +8:0000000000000000 0000000000000000" },
    { "move8 (a2),(a0)", 88, 2, "----- +192:8BC0F52A5F94C9FE" },
    { "move8 (a2)+,(a0)+", 90, 2, "----- a2+8 a0+8 +192:8BC0F52A5F94C9FE" },
    { "move8 -(a2),-(a0)", 92, 2, "----- a2-8 a0-8 +184:E3184D82B7EC2156" },
    { "move8 8(a2),(a0)", 94, 3, "----- +192:33689DD2073C71A6" },
    { "move16 (a2),(a0)", 97, 2, "----- +192:8BC0F52A5F94C9FE 33689DD2073C71A6" },
    { "move16 (a2)+,(a0)+", 99, 2, "----- a2+16 a0+16 +192:8BC0F52A5F94C9FE 33689DD2073C71A6" },
    { "move16 -(a2),-(a0)", 101, 2, "----- a2-16 a0-16 +176:3B70A5DA0F4479AE E3184D82B7EC2156" },
    { "move16 8(a2),(a0)", 103, 3, "----- +192:33689DD2073C71A6 DB10457AAFE4194E" },
    { "move16 (a2)+,(a0)+ (68040)", 106, 2, "----- a2+16 a0+16 +192:8BC0F52A5F94C9FE 33689DD2073C71A6" },
    { "move16.bm (a3),(a0)", 108, 2, "----- +193:11 +195:22F81F3344 +202:55F81F66F81F" },
    { "move16.wm (a3),(a0)", 110, 2, "----- +192:00110022 +198:3344000055F81F66" },
    { "move16.bm (a3)+,(a0)+", 112, 2, "----- a0+16 a3+16 +193:11 +195:22F81F3344 +202:55F81F66F81F" },
    { "move16c d1=0,(a2),(a0)", 114, 3, "-0100 d1=00000000" },
    { "move16c d1=5,(a2),(a0)", 117, 3, "-0000 d1=00000005 +192:8BC0F52A5F" },
    { "move16c d1=15,(a2),(a0)", 120, 3, "-0000 d1=0000000F +192:8BC0F52A5F94C9FE 33689DD2073C71" },
    { "move16c d1=16,(a2),(a0)", 123, 3, "-0000 d1=00000010 +192:8BC0F52A5F94C9FE 33689DD2073C71A6" },
    { "move16c d1=20,(a2),(a0)", 126, 3, "-0000 d1=00000014 +192:8BC0F52A5F94C9FE 33689DD2073C71A6" },
    { "move16c d19=5,(a2),(a0)", 129, 5, "-0000 d1=00000005 d19=00000005 +192:8BC0F52A5F" },
    { "move16c.bm d1=5,(a3),(a0)", 134, 3, "-0000 d1=00000005 +193:11 +195:22F8" },
    { "move16c.wm d1=5,(a3),(a0)", 137, 3, "-0000 d1=00000005 +192:00110022" },
    { "move16c.bm d1=15,(a3),(a0)", 140, 3, "-0000 d1=0000000F +193:11 +195:22F81F3344 +202:55F81F66F8" },
    { "move16c.wm d1=15,(a3),(a0)", 143, 3, "-0000 d1=0000000F +192:00110022 +198:3344000055F81F66" },
    { "addiw.l #$8001,d0", 146, 2, "11001 d0=9A8AFC6E" },
    { "addiw.l #$8001,(a2)", 148, 2, "11001 +2:752B" },
    { "cmpiw.l #$8001,d0", 150, 2, "-1001" },
    { "cmpiw.l #$8001,(a2)", 152, 2, "-1001" },
    { "atrap $A000", 154, 1, "00101 trap 10" },
    { "moviw.l #$8001,d0 cmpiw.l #$8001,d0", 155, 4, "-0100 d0=FFFF8001" },
    { "moviw.l #$8123,d0", 159, 2, "-1000 d0=FFFF8123" },
    { "moviw.l #$8123,(a2)", 161, 2, "-1000 +0:FFFF8123" },
    { "moviw.l #$8123,a3", 163, 2, "----- a3=FFFF8123" },
    { "extub.l d1", 165, 1, "-0000 d1=000000AE" },
    { "extuw.l d1", 166, 1, "-0000 d1=0000ADAE" },
    { "lea (a2),b1 lea (b1),a3", 167, 2, "----- a3-64" },
    { "... addq.l #8,b1", 169, 3, "----- a3-56" },
    { "... subq.l #1,b1", 172, 3, "----- a3-65" },
    { "... cmp.l b1,d0", 175, 2, "-?0??" },
    { "bra.s+ 130", 177, 66, "-----" },
    { "beq.s+ 130 taken", 243, 67, "-0100 d1=00000000" },
    { "beq.s+ 130 not taken", 310, 67, "-0000 d1=00000066" },
    { "bsr.s+ 130 movea.l (sp)+,a3", 377, 67, "----- a3=code+26" },
    { "bra.s+ -132", 444, 67, "-0000 d1=00000066" },
    { "dbf.l d0=$10002", 511, 7, "00000 d0=FFFFFFFF d1=00010003" },
    { "dbeq.l d0=$10002", 518, 7, "00000 d0=FFFFFFFF d1=00010003" },
    { "bank dbf.l d19=$10002", 525, 9, "00000 d1=00010003 d19=FFFFFFFF" },
    { "bank move.l d10,d19", 534, 2, "-0000 d19=45D768F7" },
    { "bank add.l d10,d19", 536, 2, "10001 d19=25D98D37" },
    { "bank sub.l d10,d19", 538, 2, "01000 d19=9A2ABB49" },
    { "bank and.l d10,d19", 540, 2, "-0000 d19=40022040" },
    { "bank or.l d10,d19", 542, 2, "-1000 d19=E5D76CF7" },
    { "bank eor.l d10,d19", 544, 2, "-1000 d19=A5D54CB7" },
    { "bank cmp.l d10,d19", 546, 2, "-1000" },
    { "bank add.l (a2),d19", 548, 2, "10011 d19=6BC3196A" },
    { "bank add.l (a2),d19 AA=BB", 550, 2, "10011 d19=6BC3196A" },
    { "bank add.l d10,(a2)", 552, 2, "01000 +0:D1985E21" },
    { "bank add.w d10,d19", 554, 2, "01010 d19=E0028D37" },
    { "bank addx.l d10,d19", 556, 2, "10001 d19=25D98D37 / ccr=1F: d19=25D98D38" },
    { "bank subx.l d10,d19", 558, 2, "01000 d19=9A2ABB49 / ccr=1F: d19=9A2ABB48" },
    { "bank abcd d10,d19", 560, 2, "" },
    { "bank sbcd d10,d19", 562, 2, "" },
    { "bank exg d10,d19", 564, 2, "" },
    { "bank exg d19,d10", 566, 2, "" },
    { "bank move.l d10,(a2)", 568, 2, "-0000 +0:45D768F7" },
    { "bank move.l (a2),d19", 570, 2, "-1000 d19=8BC0F52A" },
    { "bank move.b d10,d19", 572, 2, "-1000 d19=E00224F7" },
    { "bank moveq #5,d19", 574, 2, "-0000 d19=00000005" },
    { "bank moveq #5,d19 AA=0", 576, 2, "" },
    { "bank addq.l #1,d19", 578, 2, "01000 d19=E0022441" },
    { "bank not.l d19", 580, 2, "-0000 d19=1FFDDBBF" },
    { "bank neg.l d19", 582, 2, "10001 d19=1FFDDBC0" },
    { "bank clr.l d19", 584, 2, "-0100 d19=00000000" },
    { "bank tst.l d19", 586, 2, "-1000" },
    { "bank swap d19", 588, 2, "-0000 d19=2440E002" },
    { "bank ext.l d19", 590, 2, "-0000 d19=00002440" },
    { "bank extub.l d19", 592, 2, "-0000 d19=00000040" },
    { "bank lsl.l #4,d19", 594, 2, "00000 d19=00224400" },
    { "bank lsl.l d1,d19", 596, 3, "00000 d1=00000004 d19=00224400" },
    { "bank lsr.w #4,d19", 599, 2, "00000 d19=E0020244" },
    { "bank addi.l #$12345678,d19", 601, 4, "01000 d19=F2367AB8" },
    { "bank addiw.l #$8001,d19", 605, 3, "11001 d19=E001A441" },
    { "bank moviw.l #$8001,d19", 608, 3, "-1000 d19=FFFF8001" },
    { "bank moviw.l #$8001,d19 AA=0", 611, 3, "" },
    { "bank move.l #$12345678,d19", 614, 4, "-0000 d19=12345678" },
    { "bank move.l #$12345678,d19 AA=0", 618, 4, "" },
    { "bank cmpi.l #0,d19", 622, 4, "-1000" },
    { "bank btst #3,d19", 626, 3, "--1--" },
    { "bank bset d10,d19", 629, 2, "--1-- d19=E0822440" },
    { "bank mulu.w d10,d19", 631, 2, "-0000 d19=0EDCF9C0" },
    { "bank muls.w d10,d19", 633, 2, "-0000 d19=0EDCF9C0" },
    { "bank divu.w d10,d19", 635, 2, "-??10" },
    { "bank bfextu d10{4:8},d19", 637, 3, "-0000 d19=0000005D" },
    { "bank bfins d19,d10{4:8}", 640, 3, "-0000 d10=440768F7" },
    { "bank seq d19", 643, 2, "----- d19=E0022400 / ccr=1F: d19=E00224FF" },
    { "bank movea.l d10,a3", 645, 2, "----- a3=45D768F7" },
    { "bank adda.l d10,a3", 647, 2, "" },
    { "bank perm #@3325,d10,d19", 649, 3, "----- d19=F7F76802" },
    { "bank pack d10,d19,#0", 652, 3, "----- d19=E0022487" },
    { "bank unpk d10,d19,#0", 655, 3, "----- d19=E0020F07" },
    { "bank movea.l d10,a3 AA=1 BB=0", 658, 4, "" },
    { "bank movea.l d18,a3 AA=2 BB=0", 662, 4, "" },
    { "bank movea.l d26,a3 AA=3 BB=0", 666, 4, "" },
    { "bank movea.l d10,a3 AA=1 BB=1", 670, 4, "" },
    { "bank movea.l d2,a3 AA=0 BB=1", 674, 4, "" },
    { "bank movea.l d2,a3 no BANK", 678, 4, "" },
    { "bank movea.w d10,a3 AA=1 BB=0", 682, 4, "" },
    { "bank movea.w d18,a3 AA=2 BB=0", 686, 4, "" },
    { "bank movea.w d26,a3 AA=3 BB=0", 690, 4, "" },
    { "bank movea.w d10,a3 AA=1 BB=1", 694, 4, "" },
    { "bank movea.w d2,a3 AA=0 BB=1", 698, 4, "" },
    { "bank movea.w d2,a3 no BANK", 702, 4, "" },
    { "bank adda.l d10,a3 AA=1 BB=0", 706, 4, "" },
    { "bank adda.l d18,a3 AA=2 BB=0", 710, 4, "" },
    { "bank adda.l d26,a3 AA=3 BB=0", 714, 4, "" },
    { "bank adda.l d10,a3 AA=1 BB=1", 718, 4, "" },
    { "bank adda.l d2,a3 AA=0 BB=1", 722, 4, "" },
    { "bank adda.l d2,a3 no BANK", 726, 4, "" },
    { "bank adda.w d10,a3 AA=1 BB=0", 730, 4, "" },
    { "bank adda.w d18,a3 AA=2 BB=0", 734, 4, "" },
    { "bank adda.w d26,a3 AA=3 BB=0", 738, 4, "" },
    { "bank adda.w d10,a3 AA=1 BB=1", 742, 4, "" },
    { "bank adda.w d2,a3 AA=0 BB=1", 746, 4, "" },
    { "bank adda.w d2,a3 no BANK", 750, 4, "" },
    { "bank suba.l d10,a3 AA=1 BB=0", 754, 4, "" },
    { "bank suba.l d18,a3 AA=2 BB=0", 758, 4, "" },
    { "bank suba.l d26,a3 AA=3 BB=0", 762, 4, "" },
    { "bank suba.l d10,a3 AA=1 BB=1", 766, 4, "" },
    { "bank suba.l d2,a3 AA=0 BB=1", 770, 4, "" },
    { "bank suba.l d2,a3 no BANK", 774, 4, "" },
    { "bank cmpa.l d10,a3 AA=1 BB=0", 778, 4, "" },
    { "bank cmpa.l d18,a3 AA=2 BB=0", 782, 4, "" },
    { "bank cmpa.l d26,a3 AA=3 BB=0", 786, 4, "" },
    { "bank cmpa.l d10,a3 AA=1 BB=1", 790, 4, "" },
    { "bank cmpa.l d2,a3 AA=0 BB=1", 794, 4, "" },
    { "bank cmpa.l d2,a3 no BANK", 798, 4, "" },
    { "bank add.l to d3 d10,a3 AA=1 BB=0", 802, 4, "" },
    { "bank add.l to d3 d18,a3 AA=2 BB=0", 806, 4, "" },
    { "bank add.l to d3 d26,a3 AA=3 BB=0", 810, 4, "" },
    { "bank add.l to d3 d10,a3 AA=1 BB=1", 814, 4, "" },
    { "bank add.l to d3 d2,a3 AA=0 BB=1", 818, 4, "" },
    { "bank add.l to d3 d2,a3 no BANK", 822, 4, "" },
    { "bank move.l to d3 d10,a3 AA=1 BB=0", 826, 4, "" },
    { "bank move.l to d3 d18,a3 AA=2 BB=0", 830, 4, "" },
    { "bank move.l to d3 d26,a3 AA=3 BB=0", 834, 4, "" },
    { "bank move.l to d3 d10,a3 AA=1 BB=1", 838, 4, "" },
    { "bank move.l to d3 d2,a3 AA=0 BB=1", 842, 4, "" },
    { "bank move.l to d3 d2,a3 no BANK", 846, 4, "" },
    { "muls.l d10,d19", 850, 2, "-1010 d19=B28AF9C0" },
    { "muls.l d10,d26:d19", 852, 2, "-1000 d19=B28AF9C0 d26=F745A873" },
    { "mulu.l d10,d19", 854, 2, "-1010 d19=B28AF9C0" },
    { "mulu.l d10,d26:d19", 856, 2, "-0000 d19=B28AF9C0 d26=3D1D116A" },
    { "divu.l d10=7,d19 (Dr=0)", 858, 4, "-0000 d0=00000002 d10=00000007 d19=20004E52" },
    { "divu.l d10=7,d19 (Dr=19)", 862, 4, "-0000 d10=00000007 d19=20004E52" },
    { "divs.l d10=7,d19 (Dr=19)", 866, 4, "-1000 d10=00000007 d19=FB6E052E" },
    { "divul.l d10=7,d26:d19", 870, 4, "-0000 d10=00000007 d19=20004E52 d26=00000002" },
    { "divsl.l d10=7,d26:d19", 874, 4, "-1000 d10=00000007 d19=FB6E052E d26=FFFFFFFE" },
    { "divu.l d10=7,d26=3:d19 64/32", 878, 6, "-1000 d10=00000007 d19=8DB729C0 d26=00000000" },
    { "divu.l (a2),d19", 884, 2, "-0000 d19=00000001" },
    { "mac masac d1,d2", 886, 16, "-0000 d1=01020304 d2=00200030 d3=00002040 d4=FFFFDFBF" },
    { "mac maac acc0 d1,d2", 902, 16, "-0000 d1=01020304 d2=00200030 d3=00002040 d4=00000000" },
    { "mac msac acc0 d1,d2", 918, 16, "-0000 d1=01020304 d2=00200030 d3=FFFFDFBF d4=00000000" },
    { "mac maaac d1,d2", 934, 16, "-0000 d1=01020304 d2=00200030 d3=00002040 d4=00002040" },
    { "mac mssac d1,d2", 950, 16, "-0000 d1=01020304 d2=00200030 d3=FFFFDFBF d4=FFFFDFBF" },
    { "mac masac << d1,d2", 966, 16, "-0000 d1=01020304 d2=00200030 d3=00004081 d4=FFFFBF7E" },
    { "mac masac >> d1,d2", 982, 16, "-0000 d1=01020304 d2=00200030 d3=00001020 d4=FFFFEFDF" },
    { "mac maac.w (bit 15) d1,d2", 998, 16, "" },
    { "mac maac acc1 (AcA=AcB=1) d1,d2", 1014, 16, "-0000 d1=01020304 d2=00200030 d3=00000000 d4=00002040" },
    { "mac maac twice, acc0 read twice", 1030, 18, "-0000 d1=01020304 d2=00200030 d3=00004081 d4=00000000" },
    { "mac maac (a2),d2", 1048, 16, "-0000 d1=01020304 d2=00200030 d3=FFF17808 d4=00000000" },
    { "mac maac d10,d19", 1064, 16, "-0000 d1=01020304 d2=00200030 d3=F745A873 d4=00000000" },
    { "perm #@3325,d0,d1", 1080, 2, "----- d1=6D6D7CAC" },
    { "perm #@0123,d0,d1", 1082, 2, "----- d1=9A8B7C6D" },
    { "perm #@4567,d0,d1", 1084, 2, "-----" },
    { "perm #@3325,a0=$00112233,d1", 1086, 5, "----- d1=333322AC a0=00112233" },
    { "ori #$800,sr move sr,d1 andi #$F7FF,sr move sr,d0", 1091, 6, "" },
};
#define NCASES (sizeof cases / sizeof cases[0])

static const u8 masked[16] = { 0x00, 0x11, 0x00, 0x22, 0xF8, 0x1F, 0x33, 0x44,
                               0x00, 0x00, 0x55, 0xF8, 0x1F, 0x66, 0xF8, 0x1F };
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

    s[0] = 0;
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

/* strcmp() == 0, with ? in want for a flag that the manual leaves undefined */
static int same(const char *g, const char *w)
{
    for (; *w; g++, w++) if (*w != '?' && *g != *w) return 0;
    return !*g;
}

int main(void)
{
    static char res[2][2000], all[4200];
    u32 i, j, k, t, cc[2];
    char *s;

    (void)check;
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
        s = all; memset(all, 0, sizeof all);
        for (j = 16; j; j >>= 1)
            *s++ = (cc[0] & j) == (cc[1] & j) ? (cc[0] & j ? '1' : '0') : (cc[1] & j ? '-' : '~');
        s += sprintf(s, "%s", res[0]);
        if (strcmp(res[0], res[1])) sprintf(s, " / ccr=1F:%s", res[1]);
        if (!cases[i].want[0]) AKB_INFO("%s => %s", cases[i].name, all);
        else AKB_CHECK(cases[i].name, same(all, cases[i].want), "got %s want %s", all, cases[i].want);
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
