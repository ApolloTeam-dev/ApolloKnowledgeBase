/* fpu-new-encoding: every instruction of the new FPU encoding
 * (core/cpu-68080/decoder/3dnow.md) once, with FP0-FP31, compared with
 * exact results. Run it again on every new core.
 *
 * The words are built here, because the assemblers don't know the encoding.
 * Rules used (core/cpu-68080/decoder-reading-rules.md): R = 1, FF = 11 is
 * register to register; R = 0 takes a long, single or double from memory;
 * the 5th register bit goes by field position. */
#include "../akbtest.h"
#include "../runcode.h"

static u32 two[2];

/* The high long of a double; every value here has a low long of 0. */
#define D16  0x40300000UL
#define D9   0x40220000UL
#define D2   0x40000000UL
#define DM25 0xC0040000UL       /* -2.5 */
#define DM275 0xC0060000UL      /* -2.75 */

/* op with first operand FPa (register form), b and d */
static void rrr(u32 op, u32 a, u32 b, u32 d)
{
    W(0xFC00 | (a >> 4) << 8 | (b >> 4) << 7 | (d >> 4) << 6 | (a & 15));
    W((b & 15) << 12 | (d & 15) << 8 | 0xE0 | op);
}

/* fload.d (a0)+ to fp1, fp18 and fp7 */
static void begin(u32 x, u32 y)
{
    u32a *p = (u32a *)in;

    p[0] = x; p[1] = 0; p[2] = y; p[3] = 0; p[4] = D2; p[5] = 0;
    memset(mem, 0x55, 64);
    ncode = 0;
    W(0xFC18); W(0x1041);
    W(0xFC98); W(0x2041);
    W(0xFC18); W(0x7041);
}

/* fstore.d fp20,(a1); the result must be the double with high long hi */
static void expect(const char *name, u32 hi)
{
    u32 t;

    W(0xFC91); W(0x4042);
    t = run();
    two[0] = hi; two[1] = 0;
    check(name, t, out, (u8 *)two, 8);
}

/* A compare or test, then: does the classic FBcc condition hold? */
static void flag(const char *name, u32 cc, u32 want)
{
    u32 t;

    W(0x7201); W(0xF280 | cc); W(4); W(0x7200); W(0x2281);
    t = run();
    if (t)
        AKB_FAIL(name, "trap %lu", t);
    else
        AKB_CHECK(name, *(u32a *)out == want, "condition %lu, want %lu", (u32)*(u32a *)out, want);
}

static void store(const char *name, u32 ext, u32 n)
{
    u32 t;

    W(0xFC92); W(0x2002 | ext);                     /* fstore fp18,(a2) */
    t = run();
    AKB_INFO("%s trap %lu %s", name, t, hex(mem, n));
}

int main(void)
{
    static const struct { const char *name; u8 op; u32 want; } three[] = {
        { "FADD", 0x08, 0x40390000 },               /* 9 + 16 = 25 */
        { "FSUB", 0x09, 0x401C0000 },               /* b - first: 16 - 9 = 7 */
        { "FMUL", 0x0B, 0x40620000 },               /* 144 */
    };
    static const char *const sz[] = { "long", "single", "double" };
    static const u32 nine[3][2] = { { 9, 0 }, { 0x41100000, 0 }, { D9, 0 } };
    u32 t;
    int i, k;

    AKB_BEGIN("fpu-new-encoding");
    akb_machine();
    akb_core();

    for (i = 0; i < 3; i++) {
        begin(D9, D16);
        rrr(three[i].op, 1, 18, 20);
        expect(three[i].name, three[i].want);
        for (k = 0; k < 3; k++) {                   /* first operand 9 at (a2) */
            begin(D9, D16);
            memcpy(mem, nine[k], 8);
            W(0xFCD2); W(0x2400 | k << 5 | three[i].op);
            AKB_INFO("next: %s with a %s from memory", three[i].name, sz[k]);
            expect(three[i].name, three[i].want);
        }
    }
    begin(D2, D9); rrr(0x0C, 1, 18, 20); expect("FDIV", 0x40120000);    /* 9 / 2 */
    begin(D9, D16);
    W(0xFC98); W(0x4041);                               /* fload.d (a0)+,fp20 */
    rrr(0x0A, 1, 18, 20);
    W(0xFC91); W(0x4042); t = run();
    AKB_INFO("FSUBR (planned in the sheet) 9,16 trap %lu %s", t, hex(out, 8));

    begin(D16, D9); rrr(0x0D, 1, 0, 20); expect("FSQRT", 0x40100000);
    begin(D9, D16); rrr(0x0D, 1, 1, 20); expect("FNEG", 0xC0220000);
    begin(DM25, D16); rrr(0x0D, 1, 2, 20); expect("FABS", 0x40040000);
    begin(DM275, D16); rrr(0x0D, 1, 5, 20); expect("FINT", 0xC0080000); /* -3 */
    begin(DM275, D16); rrr(0x0D, 1, 6, 20); expect("FINTRZ", 0xC0000000);
    /* fcmp fp1,fp18 sets the flags of fp18 - fp1 = 16 - 9 */
    begin(D9, D16); rrr(0x0D, 1, 3, 18); flag("FCMP-greater", 2, 1);
    begin(D9, D16); rrr(0x0D, 1, 3, 18); flag("FCMP-less", 4, 0);
    begin(D9, D9); rrr(0x0D, 1, 3, 18); flag("FCMP-equal", 1, 1);
    begin(DM25, D16); rrr(0x0D, 1, 4, 0); flag("FTST-less", 4, 1);
    begin(0, D16); rrr(0x0D, 1, 4, 0); flag("FTST-equal", 1, 1);

    /* the first operand from a data register */
    for (k = 0; k < 2; k++) {
        begin(D9, D16);
        W(0x203C); W(nine[k][0] >> 16); W(nine[k][0]);  /* move.l #,d0 */
        W(0xFCC0); W(0x2408 | k << 5);                  /* fadd d0,fp18,fp20 */
        W(0xFC91); W(0x4042);
        t = run();
        AKB_INFO("FADD %s 9 in d0 + 16 trap %lu %s", sz[k], t, hex(out, 8));
    }

    for (i = 0; i < 4; i++) {                       /* 2.75, -2.75, 16, 3e9 */
        static const u32 v[4] = { 0x40060000, DM275, D16, 0x41E65A0B };
        static const struct { const char *name; u32 ext; } f[] = {
            { "long", 0x00 }, { "single", 0x20 }, { "R1-FF00", 0x80 },
            { "R1-FF01", 0xA0 }, { "R1-FF11", 0xE0 } };
        for (k = 0; k < 5; k++) {
            begin(D9, v[i]);
            AKB_INFO("next: store the double $%08lX", v[i]);
            store(f[k].name, f[k].ext, 8);
            begin(D9, v[i]);
            for (t = 0; t < 30; t++) W(0x4E71);     /* the load is finished */
            store(f[k].name, f[k].ext, 8);
        }
        begin(D9, v[i]);
        W(0x7200); W(0xFC81); W(0x2002); W(0x2281); /* fstore.l fp18,d1 */
        t = run();
        AKB_INFO("fstore long to d1 trap %lu %s", t, hex(out, 4));
    }

    /* fstorem.d fp18-fp20 (Count 2) and floadm back into fp1-fp3 */
    begin(D9, D16); rrr(0x08, 1, 18, 20);
    W(0xFC9A); W(0x2246); W(0x228A);                    /* (a2)+; move.l a2,(a1) */
    t = run();
    AKB_INFO("FstoreM.d fp18 count 2 trap %lu a2 +%ld %s %s", t,
             (long)(*(u32a *)out - (u32)mem), hex(mem, 32), hex(mem + 32, 8));
    begin(D9, D16);
    memcpy(mem, in, 24);
    W(0xFC1A); W(0x1245);                               /* floadm.d (a2)+,fp1-fp3 */
    W(0xFC19); W(0x1042); W(0xFC19); W(0x2042); W(0xFC19); W(0x3042);
    W(0x228A);
    t = run();
    AKB_INFO("FloadM.d fp1 count 2 trap %lu a2 +%ld %s", t,
             (long)(*(u32a *)(out + 24) - (u32)mem), hex(out, 24));
    return AKB_END();
}
