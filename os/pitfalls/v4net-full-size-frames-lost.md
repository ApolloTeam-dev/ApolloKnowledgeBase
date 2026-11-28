---
title: v4net.device before 3.1 loses full-size Ethernet frames
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [source-code]
components: [devs]
applies_to:
  core: "Core 12856"
  os: [apolloos-r10, amigaos-3.9]
  mode: [os-friendly]
  board: [v4-unicorn]
tags: [network, ethernet, v4net, mtu, mss, tcp, arostcp, amitcp-ng, bsdsocket, stall]
related:
  - os/pitfalls/v4-rom-modules-and-reset.md
  - guides/testing-on-v4-hardware.md
sources:
  - "V4Net source (github.com/ApolloTeam-dev/V4Net): source/v4net/v4l.c (v4l_TransmitFrame), source/v4net/hwprivate.h, CHANGELOG.txt"
  - "ApolloTeam-dev/V4Net pull request #1 (fix: MTU 1498, v4net.device 3.1)"
  - "ApolloTeam-dev/ApolloSoftware: Drivers/v4net.device/3.1-beta"
  - "ApolloOS source: workbench/network/stacks/AROSTCP/bsdsocket/netinet/tcp_usrreq.c, tcp_output.c"
  - "AmiTCP_NG source (github.com/MW0MWZ/AmiTCP_NG): src/netinet/tcp_usrreq.c, src/net/ng_ifconfig.c"
  - "WDrijver/ApolloExplorer pull request #9"
  - "lessons/2026-11-apolloexplorer.md"
---

## Symptom

A TCP connection from the V4 stalls as soon as the V4 sends more than about
1.4 KB in one go. Small replies keep arriving, and data sent *to* the V4
arrives fine, so the connection looks alive but "unstable".

## Cause

`v4net.device` 3.0 does not transmit a 1513- or 1514-byte Ethernet frame
(a 1499- or 1500-byte IP packet). The reason is in the driver (SRC): since
2.97.2, `v4l_TransmitFrame` declares the TX length rounded up to a longword, the length it actually
pushes into the TX FIFO (a fix for dropped frames on IceDrake cores 11901
and 12205, `CHANGELOG.txt`). A 1513- or 1514-byte frame is then declared as
1516 bytes, 1520 with the CRC: over the 1518-byte Ethernet limit, so the MAC
never sends it.

The driver still reported an MTU of 1500, so the TCP/IP stack built
1500-byte packets: TCP used an MSS of 1460, and every full-size segment was
lost and retransmitted at the same size forever.

**Fixed in `v4net.device` 3.1** (24.11.2026, in ApolloSoftware as
`Drivers/v4net.device/3.1-beta`): the driver reports an MTU of 1498 to every
stack (`S2_DEVICEQUERY`, and the netdev personality) and clamps `MTU=` in
its config to 1498 (SRC: `HW_MAX_MTU` in `source/v4net/hwprivate.h`).

Not yet known: which releases before 2.97.2 are unaffected, and how 3.1
behaves under AmigaOS 3.9 and 3.2.

## Wrong

```c
/* Server: accept and send.  With v4net.device 3.0, every reply over
   ~1.4 KB never arrives. */
SOCKET client = accept( listenSocket, (struct sockaddr *)&addr, &addrLen );
send( client, reply, replyLength, 0 );
```

## Right

**Use `v4net.device` 3.1 or later.** Then nothing is needed in the stack
configuration or in the program. Check with
`Version DEVS:Networks/v4net.device`.

**With an older `v4net.device`**, keep packets at 1498 bytes or below. In
order of preference:

1. **In the stack's interface file (AmiTCP_NG):** AmiTCP_NG reads `mtu=` from
   `DEVS:NetInterfaces/V4net` (SRC: `src/net/ng_ifconfig.c`; it is clamped to
   the device MTU). Add the line and restart the network (power-cycle the
   V4):

   ```text
   mtu=1492
   ```

   The interface file in ApolloSoftware's v4net.device 3.0-beta and
   3.1-beta already has this line.

2. **In one program: `TCP_MAXSEG` on the connected socket.** AROSTCP
   (ApolloOS) only lets `TCP_MAXSEG` lower the MSS a connection has
   negotiated (SRC: `tcp_usrreq.c` accepts a value only when it is
   `<= tp->t_maxseg`). On a listen socket `t_maxseg` is still the 512-byte
   default, so 1400 is refused there with `EINVAL`. `tcp_output.c` caps every
   segment at `t_maxseg` (SRC). AmiTCP_NG 4.1.8 does not implement
   `TCP_MAXSEG` at all: setting it returns `EINVAL` ("not yet", SRC:
   `src/netinet/tcp_usrreq.c`), so check the result.

   ```c
   /* Server: after accept().  A client: after connect(). */
   SOCKET client = accept( listenSocket, (struct sockaddr *)&addr, &addrLen );
   int maxSegmentSize = 1400;      /* 1400 + 40 bytes headers + TCP options < 1498 */
   if( setsockopt( client, IPPROTO_TCP, TCP_MAXSEG, &maxSegmentSize, sizeof( maxSegmentSize ) ) < 0 )
   {
       /* Not supported by this stack (AmiTCP_NG): large sends will stall
          unless the MTU is lowered in the driver or interface config. */
   }
   send( client, reply, replyLength, 0 );
   ```

   `TCP_MAXSEG` is `0x02` in the ApolloCrossDev NDK header (`netinet/tcp.h`),
   AROSTCP and AmiTCP_NG. Don't build this into a program for new drivers:
   ApolloExplorer 1.4.5 drops it again now that 3.1 is out.

## Detection

- Check the driver version: `Version DEVS:Networks/v4net.device`.
- A TCP service on the V4 whose small replies work but whose large ones
  never arrive (the client receives not even the first byte).

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Since 2.97.2 the declared TX length is rounded up to a longword: 1513/1514 bytes become 1516, 1520 with CRC | (SRC) | any | V4Net `v4l_TransmitFrame`, `CHANGELOG.txt` 2.97.2 |
| `TCP_MAXSEG` can only lower `t_maxseg`; `tcp_output()` caps segments at it | (SRC) | any | AROSTCP `tcp_usrreq.c`, `tcp_output.c` |
| AmiTCP_NG rejects `TCP_MAXSEG` with `EINVAL`; reads `mtu=` per interface | (SRC) | any | AmiTCP_NG `src/netinet/tcp_usrreq.c`, `src/net/ng_ifconfig.c` |
