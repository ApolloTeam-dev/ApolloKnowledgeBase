# case list: name | words (hex)
C=[]
def c(n,*w): C.append((n,[x for s in w for x in ([s] if isinstance(s,int) else [int(y,16) for y in s.split()])]))
for op,n in ((0x14,'movs'),(0x16,'movz')):
    c(n+'.b (a2),d1',0x0E12,0x1000|op); c(n+'.b (a2),d19',0x0E12,0x3080|op)
    c(n+'.b d10,d27',0x0E02,0x31C0|op); c(n+'.w (a2)+,d1',0x0E5A,0x1000|op)
    c(n+'.w d10,d27',0x0E42,0x31C0|op)
    c(n+'.b d1,(a2)',0x0E12,0x1800|op); c(n+'.w d19,(a2)',0x0E52,0x3880|op)
    c(n+'.b d1,(a2)+',0x0E1A,0x1800|op)
c('movex.w (a2),d1','0E52 1010');c('movex.l (a2),d1','0E92 1010');c('movex.l d10,d27','0E82 31D0')
c('movex.w d10,d27','0E42 31D0');c('movex.l d19,(a2)','0E92 3890');c('movex.w d19,(a2)','0E52 3890');c('movex.l (a2),a3','0E92 B010')
c('moveh d1,(a2)','0E52 1813');c('moveh (a2),d1','0E52 1013');c('moveh d19,(a2)','0E52 3893');c('moveh (a2),d19','0E52 3093');c('moveh d10,d27','0E42 31D3')
for s,z in ((0,'b'),(1,'w'),(2,'l')):
    c(f'move2.{z} (a2),d1:d2',0x0E12|s<<6,0x1402); c(f'move2.{z} d19:d26,(a2)',0x0E12|s<<6,0x3CB2)
c('move2.l (a2)+,d19:d26','0E9A 34B2');c('move2.l (a2),d1:a3','0E92 140B')
for s,z in ((0,'clr8'),(1,'clr16')):
    b=s<<6
    c(z+' (a0)',0x0E10|b,0x081E);c(z+' (a2)+',0x0E1A|b,0x081E);c(z+' -(a2)',0x0E22|b,0x081E);c(z+' 8(a2)',0x0E2A|b,0x081E,8)
for s,z in ((4,'move8'),(5,'move16')):
    b=s<<12|0x400
    c(z+' (a2),(a0)',0x0ED2,b|0x10);c(z+' (a2)+,(a0)+',0x0EDA,b|0x18);c(z+' -(a2),-(a0)',0x0EE2,b|0x20);c(z+' 8(a2),16(a0)',0x0EEA,b|0x28,8,16)
c('move16 (a2)+,(a0)+ (68040)','F622 8000')
c('move16.bm (a3),(a0)','0ED3 C410');c('move16.wm (a3),(a0)','0ED3 D410');c('move16.bm (a3)+,(a0)+','0EDB C418')
for n in (0,5,15,16,20): c(f'move16c d1={n},(a2),(a0)',0x7200|n,'04D2 0C10')
c('move16c d19=5,(a2),(a0)','7205 0E01 3096 04D2 9C10')
for n in (5,15): c(f'move16c.bm d1={n},(a3),(a0)',0x7200|n,'0AD3 0C10');c(f'move16c.wm d1={n},(a3),(a0)',0x7200|n,'0CD3 0C10')
c('addiw.l #$8001,d0','06C0 8001');c('addiw.l #$8001,(a2)','06D2 8001')
c('cmpiw.l #$8001,d0','4E00 8001');c('moviw.l #$8001,d0 cmpiw.l #$8001,d0','303D 8001 4E00 8001')
c('moviw.l #$8123,d0','303D 8123');c('moviw.l #$8123,(a2)','34BD 8123');c('moviw.l #$8123,a3','367D 8123')
c('extub.l d1','4BC1');c('extuw.l d1','4DC1')
c('lea (a2),b1 lea (b1),a3','4352 47C9');c('... addq.l #8,b1','4352 5009 47C9');c('... subq.l #1,b1','4352 5309 47C9');c('... cmp.l b1,d0','4352 C181')
c('movea.l d0,b1 lea (b1),a3','4352 1240 47C9');c('movea.l (a2),b1 lea (b1),a3','4352 1252 47C9');c('lea (a2),b1 move.l b1,d0','4352 1009')
F=[0x7255]*65
c('bra.s+ 130',0x6003,*F);c('beq.s+ 130 taken',0x7200,0x6703,*F);c('beq.s+ 130 not taken',0x7201,0x6703,0x7266,*([0x4E71]*64))
c('bsr.s+ 130 movea.l (sp)+,a3',0x6103,*F,0x265F)
c('bra.s+ -132',0x6003,0x7266,0x6000,0x0080,*([0x7255]*62),0x60FD)
c('dbf.l d0=$10002','203C 0001 0002 7200 5281 51C8 FFFD');c('dbeq.l d0=$10002','203C 0001 0002 7200 5281 57C8 FFFD')
c('bank dbf.l d19=$10002','710A 263C 0001 0002 7200 5281 710A 51CB FFFB')
B=[('move.l d10,d19','7106 2602'),('add.l d10,d19','7106 D682'),('sub.l d10,d19','7106 9682'),('and.l d10,d19','7106 C682'),('or.l d10,d19','7106 8682'),
('eor.l d10,d19','7106 B583'),('cmp.l d10,d19','7106 B682'),('add.l (a2),d19','7102 D692'),('add.l (a2),d19 AA=BB','710A D692'),('add.l d10,(a2)','7104 D592'),('add.w d10,d19','7106 D642'),
('addx.l d10,d19','7106 D782'),('subx.l d10,d19','7106 9782'),('abcd d10,d19','7106 C702'),('sbcd d10,d19','7106 8702'),('exg d10,d19','7106 C543'),('exg d19,d10','7106 C742'),
('move.l d10,(a2)','7104 2482'),('move.l (a2),d19','7102 2612'),('move.b d10,d19','7106 1602'),
('moveq #5,d19','710A 7605'),('moveq #5,d19 AA=0','7102 7605'),('addq.l #1,d19','710A 5283'),('not.l d19','710A 4683'),('neg.l d19','710A 4483'),('clr.l d19','710A 4283'),('tst.l d19','710A 4A83'),('swap d19','710A 4843'),('ext.l d19','710A 48C3'),('extub.l d19','710A 4BC3'),
('lsl.l #4,d19','710A E98B'),('lsl.l d1,d19','7204 7102 E3AB'),('lsr.w #4,d19','710A E84B'),
('addi.l #$12345678,d19','710A 0683 1234 5678'),('addiw.l #$8001,d19','710A 06C3 8001'),('moviw.l #$8001,d19','710A 363D 8001'),('moviw.l #$8001,d19 AA=0','7102 363D 8001'),('move.l #$12345678,d19','710A 263C 1234 5678'),('move.l #$12345678,d19 AA=0','7102 263C 1234 5678'),('cmpi.l #0,d19','710A 0C83 0000 0000'),
('btst #3,d19','710A 0803 0003'),('bset d10,d19','7106 05C3'),('mulu.w d10,d19','7106 C6C2'),('muls.w d10,d19','7106 C7C2'),('divu.w d10,d19','7106 86C2'),
('bfextu d10{4:8},d19','7106 E9C2 3108'),('bfins d19,d10{4:8}','7109 EFC2 3108'),('seq d19','710A 57C3'),('movea.l d10,a3','7104 2642'),('adda.l d10,a3','7104 D7C2'),('perm #@3325,d10,d19','7106 4CC2 36D5'),
('pack d10,d19,#0','7106 8742 0000'),('unpk d10,d19,#0','7106 8782 0000'),
('add.l d1,d2 to d3 (CCccc=1)','7301 D481'),]
B=B[:-1]
for n,w in B: c('bank '+n,w)
S='7105 7407 '
c('muls.l d10,d19','4C02 3980');c('muls.l d10,d26:d19','4C02 3D9A');c('mulu.l d10,d19','4C02 3180');c('mulu.l d10,d26:d19','4C02 359A')
c('divu.l d10=7,d19 (Dr=0)',S,'4C42 3180');c('divu.l d10=7,d19 (Dr=19)',S,'4C42 3193');c('divs.l d10=7,d19 (Dr=19)',S,'4C42 3993')
c('divul.l d10=7,d26:d19',S,'4C42 319A');c('divsl.l d10=7,d26:d19',S,'4C42 399A')
c('divu.l d10=7,d26=3:d19 64/32',S,'710F 7403 4C42 359A');c('divu.l (a2),d19','4C52 3093')
I='4E7A 381C 4E7A 481D 223C 0102 0304 243C 0020 0030 '
R=' 4E7A 381C 4E7A 481D'
for n,w in (('masac','2430'),('maac acc0','2020'),('msac acc0','2C20'),('maaac','2030'),('mssac','2C30'),('masac <<','2434'),('masac >>','243C'),('maac.w (bit 15)','A020'),('maac acc1 (AcA=AcB=1)','2031')):
    c('mac '+n+' d1,d2',I,'4C01 '+w,R)
c('mac maac twice, acc0 read twice',I,'4C01 2020 4C01 2020 4E7A 381C 4E7A 481C')
c('mac maac (a2),d2',I,'4C12 2020',R);c('mac maac d10,d19',I,'4C02 31A0',R)
c('perm #@3325,d0,d1','4CC0 16D5');c('perm #@0123,d0,d1','4CC0 1053');c('perm #@4567,d0,d1','4CC0 1977');c('perm #@3325,a0=$00112233,d1','207C 0011 2233 4CC8 16D5')
c('ori #$800,sr move sr,d1 andi #$F7FF,sr move sr,d0','007C 0800 40C1 027C F7FF 40C0')
out=[]
flat=[]
for n,w in C:
    out.append(f'    {{ "{n}", {len(flat)}, {len(w)}, "" }},'); flat+=w
print(len(C),len(flat),max(len(w) for _,w in C))
L=['static const u16 words[] = {']
for i in range(0,len(flat),10): L.append('    '+' '.join(f'0x{x:04X},' for x in flat[i:i+10]))
L.append('};'); open('/tmp/words.h','w').write('\n'.join(L)+'\n'); open('/tmp/cases.h','w').write('\n'.join(out)+'\n')
