/* ammx-128bit: every 128-bit AMMX instruction of the core developer's
 * decoder sheet (core/cpu-68080/decoder/ammx.md), run once on known data and
 * compared with what core/cpu-68080/prm/ammx/ says it does. Run it again on
 * every new core. INFO lines show the raw result of the instructions whose
 * behaviour is not described yet.
 *
 * The words are built here, because vasm only knows the older 64-bit AMMX.
 * Rules used (core/cpu-68080/decoder-reading-rules.md): word 2 bit 6 = 1 is
 * the 128-bit form, and the 5th register bit goes by field position. */
#include "../akbtest.h"
#include "../runcode.h"

/* in[] holds V2 (first operand), V3 (b), V4 (d before) and V5 */
#define A (in)
#define B (in + 16)
#define D (in + 32)

static u8 want[64];

static u32 w1(u32 ea, u32 b, u32 d) { return 0xFE00 | (b >> 4) << 7 | (d >> 4) << 6 | ea; }
static u32 w2(u32 b, u32 d, u32 op) { return (b & 15) << 12 | (d & 15) << 8 | 0x40 | op; }

static void begin(void)
{
    ncode = 0;
    memcpy(mem, A, 16);
    W(0xFE10); W(0x2343);                           /* vloadm (a0),v2-v5 */
}

static u32 finish(void)
{
    W(0xFE11); W(0x2345);                           /* vstorem v2-v5,(a1) */
    return run();
}

/* op v2,v3,v4: V4 is at out+32 */
static u32 op3(u32 op)
{
    begin();
    W(w1(2, 3, 4)); W(w2(3, 4, op));
    return finish();
}

enum { BY, WO };
static u32 lane(u32 op, u32 a, u32 b)
{
    long sa = (short)a, sb = (short)b, v;

    switch (op) {
    case 0x08: return a & b;
    case 0x09: return a | b;
    case 0x0A: return a ^ b;
    case 0x0B: return ~a & b;
    case 0x0C: return ~(a | b);
    case 0x10: case 0x11: return a + b;
    case 0x12: case 0x13: return b - a;
    case 0x14: v = a + b; return v > 255 ? 255 : v;
    case 0x15: v = a + b; return v > 65535 ? 65535 : v;
    case 0x16: case 0x17: v = (long)b - (long)a; return v < 0 ? 0 : v;
    case 0x18: return (u32)(sa * sb) >> 8;
    case 0x1A: return (u32)(sa * sb) >> 16;
    case 0x1B: return (u32)(sa * sb);
    case 0x28: return (a + b + 1) >> 1;
    }
    return 0;
}

static const struct { const char *name; u8 op, size; } lanes[] = {
    { "VAND", 0x08, BY }, { "VOR", 0x09, BY }, { "VEOR", 0x0A, BY },
    { "VANDN", 0x0B, BY }, { "VNOR", 0x0C, BY },
    { "VADD.B", 0x10, BY }, { "VADD.W", 0x11, WO },
    { "VSUB.B", 0x12, BY }, { "VSUB.W", 0x13, WO },
    { "VADDus.B", 0x14, BY }, { "VADDus.W", 0x15, WO },
    { "VSUBus.B", 0x16, BY }, { "VSUBus.W", 0x17, WO },
    { "VMUL88", 0x18, WO }, { "VMULHW", 0x1A, WO }, { "VMULLW", 0x1B, WO },
    { "VAVG.B", 0x28, BY },
};

static void expect_lanes(u32 op, int size)
{
    int i;

    if (size == BY)
        for (i = 0; i < 16; i++) want[i] = (u8)lane(op, A[i], B[i]);
    else
        for (i = 0; i < 8; i++) p16(want, i, lane(op, g16(A, i), g16(B, i)));
}

static void lane_tests(void)
{
    char name[24];
    u32 t;
    int i;

    for (i = 0; i < (int)(sizeof lanes / sizeof lanes[0]); i++) {
        expect_lanes(lanes[i].op, lanes[i].size);
        t = op3(lanes[i].op);
        check(lanes[i].name, t, out + 32, want, 16);
        begin();                                    /* first operand (a2) */
        W(w1(0x12, 3, 4)); W(w2(3, 4, lanes[i].op));
        t = finish();
        strcpy(name, lanes[i].name); strcat(name, "-mem");
        check(name, t, out + 32, want, 16);
    }
    /* VAND v18,v19,v20: the 5th register bits A, B and D */
    expect_lanes(0x08, BY);
    ncode = 0;
    W(0xFE90); W(0x2343);                           /* vloadm (a0),v18-v21 */
    W(0xFFC2); W(0x3448);
    W(0xFE91); W(0x2345);                           /* vstorem v18-v21,(a1) */
    t = run();
    check("VAND-v16-v31", t, out + 32, want, 16);
}

static void bit_tests(void)
{
    u32 t;
    int i, k;

    for (i = 0; i < 16; i++) want[i] = (A[i] & B[i]) | (D[i] & ~B[i]);
    t = op3(0x0D);
    check("BSEL", t, out + 32, want, 16);

    memset(want, 0, 16);                            /* word n = bit 7-n of 16 bytes */
    for (i = 0; i < 128; i++)
        if (A[i & 15] >> (7 - (i >> 4)) & 1)
            want[(i >> 3)] |= 0x80 >> (i & 7);
    begin(); W(0xFE02); W(0x044E); t = finish();
    check("C2P", t, out + 32, want, 16);

    memset(want, 0, 16);                            /* the reverse */
    for (i = 0; i < 128; i++)
        if (A[i >> 3] & 0x80 >> (i & 7))
            want[i & 15] |= 0x80 >> (i >> 4);
    begin(); W(0xFE02); W(0x044F); t = finish();
    check("P2C", t, out + 32, want, 16);

    for (k = 0; k < 2; k++) {                       /* all 128 bits by 1 */
        for (i = 0; i < 16; i++)
            want[i] = k ? A[i] << 1 | (i < 15 ? A[i + 1] >> 7 : 0)
                        : A[i] >> 1 | (i ? A[i - 1] << 7 : 0);
        begin(); W(0xFE02); W(0x1470 | k); t = finish();
        check(k ? "VLSL1" : "VLSR1", t, out + 32, want, 16);
    }
}

static void colour_tests(void)
{
    static const u8 from[8] = { 0, 1, 4, 5, 2, 3, 6, 7 };
    u32 t, c, r, g, b;
    int i;

    for (i = 0; i < 16; i++) {                      /* VMULA: alpha = A's top byte */
        u32 al = A[i & ~3], v = al == 255 ? B[i] : A[i] + (al * B[i] >> 8);
        want[i] = !(i & 3) ? 0 : v > 255 ? 255 : v;
    }
    t = op3(0x19);
    check("VMULA", t, out + 32, want, 16);

    for (i = 0; i < 8; i++) {                       /* D high, B high, D low, B low */
        const u8 *p = (i & 2 ? B : D) + 8 * (i >> 2) + 4 * (i & 1);
        p16(want, i, (p[1] & 0xF8) << 8 | (p[2] & 0xFC) << 3 | p[3] >> 3);
    }
    begin(); W(0xFE12); W(0x3447); t = finish();    /* packpix v3,v4,(a2) */
    check("PACKPIX", t, mem, want, 16);

    for (i = 0; i < 8; i++) {
        c = g16(A, from[i]);
        r = c >> 11; g = c >> 5 & 63; b = c & 31;
        want[4 * i] = 0;
        want[4 * i + 1] = r << 3 | r >> 2;
        want[4 * i + 2] = g << 2 | g >> 4;
        want[4 * i + 3] = b << 3 | b >> 2;
    }
    begin(); W(0xFE02); W(0x0460); t = finish();    /* unpackpix v2,v4:v5 */
    check("UNPACKPIX", t, out + 32, want, 32);
}

static void pair_tests(void)
{
    static const char *const name[] = { "MERGEB", "MERGEW", "MERGEL" };
    u8 keep[32];
    u32 t;
    int k, i, j, sz;

    for (k = 0; k < 3; k++) {                       /* b first, then the (ea) lane */
        sz = 1 << k;
        for (i = 0; i < 16 / sz; i++)
            for (j = 0; j < sz; j++) {
                want[2 * i * sz + j] = B[i * sz + j];
                want[2 * i * sz + sz + j] = A[i * sz + j];
            }
        t = op3(0x22 + k);
        check(name[k], t, out + 32, want, 32);
    }
    for (i = 0; i < 16; i++) { want[2 * i] = 0; want[2 * i + 1] = A[i]; }
    t = op3(0x21);
    check("UNPACKBUSW", t, out + 32, want, 32);

    /* packuswb v3,v4,(a2): the words of d first, then those of b */
    memcpy(keep, B, 32);
    for (i = 0; i < 8; i++) {
        p16(D, i, i + 1); p16(B, i, i + 9);
    }
    p16(D, 2, 256); p16(D, 5, 0xFFFF); p16(B, 1, 0x7FFF); p16(B, 6, 0x8000);
    for (i = 0; i < 16; i++) {
        long v = (short)g16(i < 8 ? D : B, i & 7);
        want[i] = v < 0 ? 0 : v > 255 ? 255 : v;
    }
    begin(); W(0xFE12); W(0x3446); t = finish();
    check("PACKUSWB", t, mem, want, 16);
    begin(); W(0xFE05); W(0x3446); t = finish();
    AKB_INFO("PACKUSWB to v5 trap %lu %s", t, hex(out + 48, 16));
    memcpy(B, keep, 32);
}

static void move_tests(void)
{
    static const struct { const char *name; u16 op; u8 size; } sp[] = {
        { "SPLATB", 0x4441, 1 }, { "SPLATW", 0xC441, 2 }, { "SPLATL", 0x8441, 4 } };
    u32 t, a2;
    int k, i;

    for (k = 0; k < 3; k++) {
        for (i = 0; i < 16; i++) want[i] = A[i % sp[k].size];
        begin(); W(0xFE12); W(sp[k].op); t = finish();  /* splat (a2),v4 */
        check(sp[k].name, t, out + 32, want, 16);
        for (i = 0; i < 16; i++) want[i] = A[4 - sp[k].size + i % sp[k].size];
        begin(); W(0x2210); W(0xFE01); W(sp[k].op);     /* move.l (a0),d1; splat d1,v4 */
        t = finish();
        AKB_INFO("next: %s from a data register", sp[k].name);
        check("SPLAT-Dn", t, out + 32, want, 16);
    }

    /* storemask v3,d1,(a2): mask bit 15 = byte 0, 1 = write */
    for (i = 0; i < 16; i++) want[i] = 0xA53C >> (15 - i) & 1 ? B[i] : 0x55;
    begin(); memset(mem, 0x55, 32);
    W(0x323C); W(0xA53C); W(0xFE12); W(0x3144);
    t = finish();
    check("STOREMask", t, mem, want, 16);

    /* DATASTM and DATALDM with StartReg d0, Count 3 = 4 longs */
    begin(); memset(mem, 0x55, 64); a2 = (u32)mem;
    W(0x7011); W(0x7222); W(0x7433); W(0x7644);     /* moveq to d0-d3 */
    W(0xFE1A); W(0x0300);                           /* datastm d0-d3,(a2)+ */
    W(0x228A);                                      /* move.l a2,(a1) */
    t = run();
    memset(want, 0x55, 32); memset(want, 0, 16);
    want[3] = 0x11; want[7] = 0x22; want[11] = 0x33; want[15] = 0x44;
    check("DATASTM", t, mem, want, 32);
    AKB_CHECK("DATASTM-pointer", *(u32a *)out - a2 == 16, "%lu", *(u32a *)out - a2);
    begin(); memcpy(mem, in, 64);
    W(0xFE1A); W(0x0302);                           /* dataldm (a2)+,d0-d3 */
    W(0x22C0); W(0x22C1); W(0x22C2); W(0x22C3); W(0x228A);
    t = run();
    check("DATALDM", t, out, in, 16);
    AKB_CHECK("DATALDM-pointer", *(u32a *)(out + 16) - a2 == 16, "%lu",
              *(u32a *)(out + 16) - a2);
    /* d8-d25, and SPLATL from d9: EA mode 001, register 1 */
    begin(); memcpy(mem, in, 64); memcpy(mem + 64, in, 64);
    W(0xFE5A); W(0x8102);                           /* dataldm (a2)+,d8-d25 */
    W(0xFE09); W(0x8441);                           /* splatl d9,v4 */
    W(0xFE5A); W(0x8100);                           /* datastm d8-d25,(a2)+ */
    t = finish();
    check("DATA-d8-d25", t, mem + 72, mem, 72);
    for (i = 0; i < 16; i++) want[i] = in[4 + (i & 3)];
    check("SPLATL-d9", t, out + 32, want, 16);

    /* an immediate first operand: how many words does it take? The words are
     * addq.l #1,d0, so what is left over is counted in d0. */
    begin(); W(0x7000); W(0xFE3C); W(0x3448);
    for (i = 0; i < 8; i++) W(0x5280);
    W(0x2540); W(64);                               /* move.l d0,64(a2) */
    t = finish();
    AKB_INFO("VAND #imm trap %lu words left $%08lX v4 %s", t,
             (u32)*(u32a *)(mem + 64), hex(out + 32, 16));
    AKB_INFO("  b was %s", hex(B, 16));

    /* tex (a2,a3,a4*d0),d1 and rex: byte at X 3, Y 2 of a 16-wide map.
     * Word 3 is 0, Ay, 8 bits the sheet leaves empty, 0, Ax. The two 0 bits
     * count: with 1 there ($C00B) newer cores always use byte 0.
     * Older cores need bit 15 = 1, so this check fails there.
     * The decoder sheet has EA mode 110; 101 was in it until 2026-12-28. */
    for (k = 0; k < 2; k++) {
        begin();
        for (i = 0; i < 64; i++) mem[i] = i;
        W(0x267C); W(3); W(0x8000);                     /* x = 3.5 in a3 */
        W(0x287C); W(2); W(0x4000);                     /* y = 2.25 in a4 */
        W(0x7010); W(0x7200);
        W(k ? 0xFE32 : 0xFE2A); W(0x013E); W(0x4003);
        W(0x2281);                                      /* move.l d1,(a1) */
        t = run();
        AKB_CHECK(k ? "TEX-mode-110" : "TEX-mode-101",
                  !t && *(u32a *)out == 0x23, "trap %lu d1 $%08lX", t, (u32)*(u32a *)out);
        begin(); memset(mem, 0x55, 64);
        W(0x267C); W(3); W(0x8000);
        W(0x287C); W(2); W(0x4000);
        W(0x7010); W(0x7277);
        W(k ? 0xFE32 : 0xFE2A); W(0x013F); W(0x4003);
        t = run();
        for (i = 0; i < 512 && mem[i] != 0x77; i++) ;
        AKB_CHECK(k ? "REX-mode-110" : "REX-mode-101", !t && i == 35,
                  "trap %lu byte written at %d", t, i);
    }
}

int main(void)
{
    u32 x = 0x12345678;
    int i;

    AKB_BEGIN("ammx-128bit");
    akb_machine();
    akb_core();
    for (i = 0; i < 64; i++) {
        x = x * 1103515245UL + 12345UL;
        in[i] = (u8)(x >> 16);
    }
    A[4] = 0xFF;                                    /* one pixel with alpha 255 */
    A[7] |= 1; A[8] |= 0x80;                        /* bits that a 128-bit shift moves
                                                       from one half to the other */
    lane_tests();
    bit_tests();
    colour_tests();
    pair_tests();
    move_tests();
    return AKB_END();
}
