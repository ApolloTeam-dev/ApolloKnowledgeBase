/* runcode.h: run instruction words that no assembler knows yet, built at run
 * time, for AKB tests on a V4.
 *
 * Fill code[] with W(), then call run(). The words get a0 = in, a1 = out and
 * a2 = mem, may change every integer register, and end in an rts that run()
 * adds. An instruction that the core does not have ends the run through our
 * own trap handler, and run() returns the trap number (0 = no trap).
 *
 * The words run under Disable(): no task switch between the instructions, so
 * the test does not depend on how the OS saves the V and FP registers. */
#ifndef RUNCODE_H
#define RUNCODE_H

#include <string.h>
#include <exec/tasks.h>

typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned long u32;
typedef u32 __attribute__((may_alias)) u32a;   /* a long in a byte buffer */

static u16 code[256] __attribute__((aligned(16)));
static u8 in[64] __attribute__((aligned(16)));      /* a0 */
static u8 out[256] __attribute__((aligned(16)));     /* a1 */
static u8 mem[1024] __attribute__((aligned(16)));    /* a2 */
static int ncode;

static void W(u32 w) { code[ncode++] = (u16)w; }

extern volatile u32 rc_trap __asm__("rc_trap");
extern void rc_handler(void) __asm__("rc_handler");
extern void rc_run(u8 *, u8 *, u8 *, u16 *) __asm__("rc_run");
__asm__(
    "   .data\n"
    "   .even\n"
    "rc_trap: .long 0\n"
    "rc_sp:   .long 0\n"
    "   .text\n"
    "   .even\n"
    "rc_run:\n"
    "   movem.l %d2-%d7/%a2-%a6,-(%sp)\n"
    "   move.l  48(%sp),%a0\n"
    "   move.l  52(%sp),%a1\n"
    "   move.l  56(%sp),%a2\n"
    "   move.l  60(%sp),%a3\n"
    "   move.l  %sp,rc_sp\n"
    "   jsr     (%a3)\n"
    "rc_back:\n"
    "   movem.l (%sp)+,%d2-%d7/%a2-%a6\n"
    "   rts\n"
    "rc_recover:\n"
    "   move.l  rc_sp,%sp\n"
    "   bra.w   rc_back\n"
    "rc_handler:\n"                 /* exec: trap number, then the frame */
    "   move.l  (%sp)+,rc_trap\n"
    "   move.l  #rc_recover,2(%sp)\n"
    "   rte\n");

static u32 run(void)
{
    struct Task *me = FindTask(NULL);
    APTR old = me->tc_TrapCode;

    W(0x4E75);                                      /* rts */
    memset(out, 0xA5, sizeof out);
    rc_trap = 0;
    CacheClearU();
    Disable();
    me->tc_TrapCode = (APTR)rc_handler;
    rc_run(in, out, mem, code);
    me->tc_TrapCode = old;
    Enable();
    return rc_trap;
}

static inline u32 g16(const u8 *p, int i) { return (u32)p[2 * i] << 8 | p[2 * i + 1]; }
static inline void p16(u8 *p, int i, u32 v) { p[2 * i] = (u8)(v >> 8); p[2 * i + 1] = (u8)v; }

static const char *hex(const u8 *p, int n)
{
    static char buf[4][160];
    static int k;
    char *s = buf[k = (k + 1) & 3], *r = s;
    int i;

    for (i = 0; i < n; i++) {
        *s++ = "0123456789ABCDEF"[p[i] >> 4];
        *s++ = "0123456789ABCDEF"[p[i] & 15];
        if ((i & 7) == 7 && i + 1 < n)
            *s++ = ' ';
    }
    *s = 0;
    return r;
}

/* Compare n bytes of a result with the expected bytes. */
static inline void check(const char *name, u32 trap, const u8 *got, const u8 *want, int n)
{
    if (trap)
        AKB_FAIL(name, "trap %lu", trap);
    else
        AKB_CHECK(name, memcmp(got, want, n) == 0, "got %s want %s",
                  hex(got, n), hex(want, n));
}

/* The core the test ran on: $DFF3EA (core/saga-registers/system.md). */
static void akb_core(void)
{
    AKB_INFO("core %u", *(volatile unsigned short *)0xDFF3EA);
}

#endif
