/* fpu-new-forms: operand sizes, EA modes, flags, FstoreM/FloadM of 32
 * registers, precision and side effects of the FPU. fpu-new-encoding has the
 * basic test of every instruction. Run both again on every new core.
 *
 * The words are built here, because the assemblers don't know the encoding;
 * the rules are in core/cpu-68080/decoder-reading-rules.md. Old FPU words
 * are used on purpose, to see what the current core does with them. */
#include "../akbtest.h"
#include "../runcode.h"

#define D16   0x40300000UL
#define D9    0x40220000UL
#define D2    0x40000000UL
#define D25   0x40390000UL
#define DM275 0xC0060000UL

static u32 want[2];

/* fload.d (a0)+ to fp1 and fp18; mem gets a pattern */
static void begin4(u32 x, u32 xl, u32 y, u32 yl)
{
    u32a *p = (u32a *)in;

    p[0] = x; p[1] = xl; p[2] = y; p[3] = yl;
    memset(mem, 0x55, sizeof mem);
    ncode = 0;
    W(0xFC18); W(0x1041);
    W(0xFC98); W(0x2041);
}

static void begin(u32 x, u32 y) { begin4(x, 0, y, 0); }

static void put(u32 o, const u32 *v) { memcpy(mem + o, v, 8); }

/* store fp20 and compare */
static void expect(const char *name, u32 hi)
{
    u32 t;

    W(0xFC91); W(0x4042);
    t = run();
    want[0] = hi; want[1] = 0;
    check(name, t, out, (u8 *)want, 8);
}

/* Does the classic FBcc condition hold after the words so far? */
static u32 holds(u32 cc, u32 *trap)
{
    W(0x7201); W(0xF280 | cc); W(4); W(0x7200); W(0x2281);
    *trap = run();
    return *(u32a *)out;
}

static const u32 nine[3][2] = { { 9, 0 }, { 0x41100000, 0 }, { D9, 0 } };
static const char *const sz[] = { "l", "s", "d" };
static char name[80];

static void sizes(void)
{
    static const struct { const char *name; u32 w2; u32 v[3][2]; u32 want[3]; } un[] = {
        { "FSQRT", 0x040D, { { 16, 0 }, { 0x41800000, 0 }, { D16, 0 } },
          { 0x40100000, 0x40100000, 0x40100000 } },
        { "FNEG", 0x140D, { { 9, 0 }, { 0x41100000, 0 }, { D9, 0 } },
          { 0xC0220000, 0xC0220000, 0xC0220000 } },
        { "FABS", 0x240D, { { (u32)-9, 0 }, { 0xC1100000, 0 }, { 0xC0220000, 0 } },
          { D9, D9, D9 } },
        { "FINT", 0x540D, { { (u32)-9, 0 }, { 0xC0300000, 0 }, { DM275, 0 } },
          { 0xC0220000, 0xC0080000, 0xC0080000 } },
        { "FINTRZ", 0x640D, { { (u32)-9, 0 }, { 0xC0300000, 0 }, { DM275, 0 } },
          { 0xC0220000, D2 | 0x80000000UL, D2 | 0x80000000UL } },
    };
    static const u32 twos[3][2] = { { 2, 0 }, { 0x40000000, 0 }, { D2, 0 } };
    u32 i, k, t, r;

    for (i = 0; i < 5; i++)
        for (k = 0; k < 3; k++) {                   /* op (a2),fp20 */
            begin(D9, D16);
            put(0, un[i].v[k]);
            W(0xFC52); W(un[i].w2 | k << 5);
            sprintf(name, "%s.%s-memory", un[i].name, sz[k]);
            expect(name, un[i].want[k]);
        }
    for (k = 0; k < 3; k++) {
        begin(D9, D9);
        put(0, twos[k]);
        W(0xFCD2); W(0x240C | k << 5);              /* fdiv (a2),fp18,fp20 */
        sprintf(name, "FDIV.%s-memory", sz[k]);
        expect(name, 0x40120000);

        begin(D9, D16);
        put(0, nine[k]);
        W(0xFC52); W(0x320D | k << 5);              /* fcmp (a2),fp18 */
        r = holds(2, &t);
        sprintf(name, "FCMP.%s-memory", sz[k]);
        AKB_CHECK(name, !t && r == 1, "trap %lu gt %lu", t, r);

        begin(D9, D16);
        put(0, un[2].v[k]);
        W(0xFC12); W(0x400D | k << 5);              /* ftst (a2) */
        r = holds(4, &t);
        sprintf(name, "FTST.%s-memory", sz[k]);
        AKB_CHECK(name, !t && r == 1, "trap %lu lt %lu", t, r);

        begin(D9, D16);
        put(0, nine[k]);
        W(0xFC92); W(0x4001 | k << 5);              /* fload (a2),fp20 */
        sprintf(name, "Fload.%s-memory", sz[k]);
        expect(name, D9);
    }
}

/* fadd <ea>,fp18,fp20 with 9 at the EA: 25, and the change of a2 */
static void modes(void)
{
    static const u32 size[3] = { 4, 4, 8 };
    static const struct { const char *name; u32 ea; int step; } m[] = {
        { "(An)", 0x12, 0 }, { "(An)+", 0x1A, 1 }, { "-(An)", 0x22, -1 },
        { "d16(An)", 0x2A, 0 }, { "d8(An,Dn.l)", 0x32, 0 }, { "abs.l", 0x39, 0 },
        { "d16(pc)", 0x3A, 0 }, { "#imm", 0x3C, 0 } };
    u32 i, k, j, x, t;
    long moved;

    for (i = 0; i < 8; i++)
        for (k = 0; k < 3; k++) {
            begin(D9, D16);
            put(64, nine[k]);
            x = m[i].step < 0 ? 64 + size[k] : i == 3 || i == 4 ? 0 : 64;
            W(0x45EA); W(x);                        /* lea x(a2),a2 */
            W(0x7020);                              /* moveq #32,d0 */
            if (i == 6) {                           /* the operand before the code */
                W(0x6000 | size[k]);                /* bra.s over it */
                for (j = 0; j < size[k]; j += 4) { W(nine[k][j / 4] >> 16); W(nine[k][j / 4]); }
            }
            W(0xFCC0 | m[i].ea); W(0x2408 | k << 5);
            if (i == 3) W(64);
            if (i == 4) W(0x0820);                  /* 32(a2,d0.l) */
            if (i == 5) { W((u32)(mem + 64) >> 16); W((u32)(mem + 64)); }
            if (i == 6) W((u32)(-4 - (long)size[k]));
            if (i == 7)
                for (j = 0; j < size[k]; j += 4) { W(nine[k][j / 4] >> 16); W(nine[k][j / 4]); }
            W(0x234A); W(8);                        /* move.l a2,8(a1) */
            W(0xFC91); W(0x4042);
            t = run();
            moved = (long)(*(u32a *)(out + 8) - (u32)(mem + x));
            sprintf(name, "FADD.%s-%s", sz[k], m[i].name);
            AKB_CHECK(name, !t && *(u32a *)out == D25 && moved == m[i].step * (long)size[k],
                      "trap %lu got %s a2 moved %ld", t, hex(out, 8), moved);
        }
}

/* The first operand in a register. Every register holds its own number: Dn =
 * 64 + n, FPn = 512 + n, so the result tells which one an encoding reads. */
static void registers(u32 k)
{
    u32a *d = (u32a *)(mem + 512), *p = (u32a *)(mem + 640);
    u32 j;

    begin(D9, D16);
    for (j = 0; j < 32; j++) {
        d[j] = k ? 0x42800000 + j * 0x20000 : 64 + j;
        p[2 * j] = 0x40800000 + j * 0x800; p[2 * j + 1] = 0;
    }
    W(0x45EA); W(640); W(0xFC52); W(0x0F45);    /* floadm.d (a2),fp0-fp31 */
    W(0x45EA); W((u32)-128);
    W(0xFE52); W(0x0F02);                       /* dataldm (a2),d0-d31 */
    W(0x45EA); W((u32)-512);
}

static void dataregs(void)
{
    static const u32 reg[] = { 0, 1, 7, 9, 17, 25 };
    u32 i, k, r, ea, t;

    AKB_INFO("a1 is $%08lX", (u32)out);
    for (k = 0; k < 2; k++)
        for (i = 0; i < 6; i++) {
            r = reg[i];
            ea = (r >> 4) << 8 | (r & 15);
            registers(k);
            W(0xFC80 | ea); W(0x4001 | k << 5);             /* fload dr,fp20, R = 0 */
            if (r < 8) {
                sprintf(name, "Fload.%s-d%lu", sz[k], r);
                expect(name, 0x40500000 + r * 0x4000);
            } else {
                W(0xFC91); W(0x4042);
                t = run();
                AKB_INFO("Fload.%s R0 field %lu trap %lu %s", sz[k], r, t, hex(out, 8));
            }
            registers(k);
            W(0xFC80 | ea); W(0x4081 | k << 5);             /* the same with R = 1 */
            W(0xFC91); W(0x4042);
            t = run();
            AKB_INFO("Fload.%s R1 field %lu trap %lu %s", sz[k], r, t, hex(out, 8));
            registers(k);
            W(0xFCC0 | ea); W(0x2488 | k << 5);             /* fadd ..,fp18,fp20, R = 1 */
            W(0xFC91); W(0x4042);
            t = run();
            AKB_INFO("FADD.%s R1 field %lu + 530 trap %lu %s", sz[k], r, t, hex(out, 8));
        }
    /* fstore.l fp18 to field 17: d17 or d1? */
    registers(0);
    W(0xFD81); W(0x2002);
    W(0xFE52); W(0x0F00);                       /* datastm d0-d31,(a2) */
    t = run();
    AKB_INFO("Fstore.l fp18 to field 17 trap %lu d1 %s d17 %s", t, hex(mem + 4, 4), hex(mem + 68, 4));
    /* register to register: fload fp1,fp20 and fp31,fp20 (R = 1, FF = 11) */
    registers(0);
    W(0xFC81); W(0x40E1);
    expect("Fload-fp1-fp20", 0x40800800);
    registers(0);
    W(0xFD8F); W(0x40E1);
    expect("Fload-fp31-fp20", 0x40800000 + 31 * 0x800);
}

static void flags(void)
{
    static const struct { const char *name; u32 w1, w2; } f[] = {
        { "FSUB fp1,fp18 = -7", 0xFCC1, 0x24E9 }, { "FNEG fp1", 0xFC41, 0x14ED },
        { "Fload.d (a2) = -2.75", 0xFC92, 0x4041 },
        { "FMUL (a2),fp18", 0xFCD2, 0x244B }, { "Fstore.d fp18,(a1) = -7, after a load of 16", 0xFC91, 0x2042 } };
    static const u32 neg[2] = { DM275, 0 };
    u32 i, t, r;

    for (i = 0; i < 5; i++) {
        begin(D16, i == 4 ? 0xC01C0000 : D9);
        put(0, neg);
        W(0xFC01); W(0x40ED);                   /* ftst fp1: not negative */
        W(f[i].w1); W(f[i].w2);
        r = holds(4, &t);
        AKB_INFO("flags: %s trap %lu negative %lu", f[i].name, t, r);
    }
}

static void multiple(void)
{
    u32a *p = (u32a *)mem;
    u32 i, t;

    begin(D9, D16);
    for (i = 0; i < 32; i++) { p[2 * i] = 0x3FF00000 + (i << 16) + i; p[2 * i + 1] = 0x12345678 * (i + 1); }
    W(0xFC5A); W(0x0F45);                       /* floadm.d (a2)+,fp0-fp31 */
    W(0xFC5A); W(0x0F46);                       /* fstorem.d fp0-fp31,(a2)+ */
    W(0x228A);                                  /* move.l a2,(a1) */
    t = run();
    AKB_CHECK("FloadM-FstoreM-32", !t && !memcmp(mem, mem + 256, 256)
              && *(u32a *)out - (u32)mem == 512, "trap %lu a2 +%ld %s", t,
              (long)(*(u32a *)out - (u32)mem), hex(mem + 256, 32));

    begin(D9, D16);
    W(0x45EA); W(128);
    W(0xFC01); W(0x22ED);                       /* fabs fp1,fp2 = 9 */
    W(0xFC22); W(0x1146);                       /* fstorem.d fp1-fp2,-(a2) */
    W(0x228A);
    t = run();
    AKB_INFO("FstoreM.d fp1-fp2,-(a2) trap %lu a2 %ld %s", t,
             (long)(*(u32a *)out - (u32)(mem + 128)), hex(mem + 104, 32));
    for (i = 0; i < 2; i++) {                   /* sizes l and s */
        begin(D9, D16);
        W(0xFC01); W(0x22ED);
        W(0xFC1A); W(0x1106 | i << 5);
        W(0x228A);
        t = run();
        AKB_INFO("FstoreM.%s fp1-fp2,(a2)+ trap %lu a2 +%ld %s", sz[i], t,
                 (long)(*(u32a *)out - (u32)mem), hex(mem, 24));
    }
}

/* results to compare with exact values on the host */
static void precision(void)
{
    static const struct { const char *name; u32 op, x, xl, y, yl; } p[] = {
        { "FDIV 1/3", 0x0C, 0x40080000, 0, 0x3FF00000, 0 },
        { "FDIV 2/7", 0x0C, 0x401C0000, 0, D2, 0 },
        { "FDIV 9/1.1", 0x0C, 0x3FF19999, 0x9999999A, D9, 0 },
        { "FADD 1+2^-52", 0x08, 0x3CB00000, 0, 0x3FF00000, 0 },
        { "FADD 0.1+0.2", 0x08, 0x3FB99999, 0x9999999A, 0x3FC99999, 0x9999999A },
        { "FMUL (1+2^-26)^2", 0x0B, 0x3FF00000, 0x04000000, 0x3FF00000, 0x04000000 },
        { "FMUL 0.1*0.1", 0x0B, 0x3FB99999, 0x9999999A, 0x3FB99999, 0x9999999A },
        { "FSQRT 2", 0, D2, 0, 0, 0 }, { "FSQRT 3", 0, 0x40080000, 0, 0, 0 },
        { "FSQRT 0.1", 0, 0x3FB99999, 0x9999999A, 0, 0 },
        { "FDIV 9/0", 0x0C, 0, 0, D9, 0 }, { "FSQRT -9", 0, 0xC0220000, 0, 0, 0 } };
    u32 i, t;

    for (i = 0; i < 12; i++) {
        begin4(p[i].x, p[i].xl, p[i].y, p[i].yl);
        if (p[i].op) { W(0xFCC1); W(0x24E0 | p[i].op); }
        else { W(0xFC41); W(0x04ED); }
        W(0xFC91); W(0x4042);
        t = run();
        AKB_INFO("precision %s trap %lu %s", p[i].name, t, hex(out, 8));
    }
}

/* Which registers does a microcode instruction of the old FPU change?
 * d8-d31 and fp4-fp31 get known values; the function works on fp0 = 0.5. */
static void microcode(void)
{
    static const struct { const char *name; u32 op; } f[] = {
        { "FSIN", 0x0E }, { "FCOS", 0x1D }, { "FTAN", 0x0F }, { "FATAN", 0x0A },
        { "FETOX", 0x10 }, { "FLOGN", 0x14 }, { "FTWOTOX", 0x11 }, { "FGETEXP", 0x1E },
        { "FMOD", 0x21 }, { "FSCALE", 0x26 } };
    static const u32 half[2] = { 0x3FE00000, 0 };
    u32a *d = (u32a *)mem, *p = (u32a *)(mem + 128);
    u32 i, j, t;

    for (i = 0; i < 10; i++) {
        begin(D9, D16);
        for (j = 0; j < 24; j++) d[j] = 0xD0000008 + j;
        for (j = 0; j < 28; j++) { p[2 * j] = 0x40000000 + (j << 16); p[2 * j + 1] = j; }
        memcpy(in + 16, half, 8);
        W(0xFC18); W(0x0041);                   /* fload.d (a0)+,fp0 */
        W(0xFE52); W(0x8702);                   /* dataldm (a2),d8-d31 */
        W(0x45EA); W(128);
        W(0xFC52); W(0x4B45);                   /* floadm.d (a2),fp4-fp31 */
        W(0xF200); W(f[i].op);                  /* fxxx fp0,fp0 */
        W(0x45EA); W(256);
        W(0xFE52); W(0x8700);                   /* datastm d8-d31,(a2) */
        W(0x45EA); W(128);
        W(0xFC52); W(0x4B46);                   /* fstorem.d fp4-fp31,(a2) */
        W(0xFC11); W(0x0042);                   /* fstore.d fp0,(a1) */
        t = run();
        AKB_INFO("%s(0.5) trap %lu %s", f[i].name, t, hex(out, 8));
        if (t) continue;
        for (j = 0; j < 24; j++)
            if (((u32a *)(mem + 384))[j] != d[j])
                AKB_INFO("%s changed d%lu to %s", f[i].name, j + 8, hex(mem + 384 + 4 * j, 4));
        for (j = 0; j < 28; j++)
            if (memcmp(mem + 512 + 8 * j, p + 2 * j, 8))
                AKB_INFO("%s changed fp%lu to %s", f[i].name, j + 4, hex(mem + 512 + 8 * j, 8));
    }
}

/* fdbf.l d0: an odd displacement makes the counter a long */
static void fdbcc(void)
{
    u32 t;

    begin(D9, D16);
    W(0x7200);                                  /* moveq #0,d1 */
    W(0x203C); W(1); W(2);                      /* move.l #$10002,d0 */
    W(0x5281);                                  /* loop: addq.l #1,d1 */
    W(0xF248); W(0); W(0xFFFB);                 /* fdbf.l d0,loop */
    W(0x2281);
    t = run();
    AKB_INFO("FDBF.L from $10002: trap %lu, %lu rounds (long 65539, word 3)", t, (u32)*(u32a *)out);
}

int main(void)
{
    setvbuf(stdout, NULL, _IOLBF, 0);
    AKB_BEGIN("fpu-new-forms");
    akb_machine();
    akb_core();
    sizes();
    modes();
    dataregs();
    flags();
    multiple();
    precision();
    microcode();
    fdbcc();
    return AKB_END();
}
