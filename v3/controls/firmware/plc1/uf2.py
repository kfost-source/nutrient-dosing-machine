"""Turns plc1.elf into plc1.uf2, the form that the chip's own loader takes as a file: python3 uf2.py plc1.elf plc1.uf2"""
import struct,sys
e=open(sys.argv[1],'rb').read(); ph,n=struct.unpack_from('<I',e,28)[0],struct.unpack_from('<H',e,44)[0]; m={}
for i in range(n):
    t,off,va,pa,size=struct.unpack_from('<5I',e,ph+32*i)
    if t==1 and size:
        for k in range(size): a=pa+k; m.setdefault(a&~255,bytearray(b'\xff'*256))[a&255]=e[off+k]
L=sorted(m); assert L[0]==0x10000000,'the program must start at the start of the memory'
with open(sys.argv[2],'wb') as f:
    for i,a in enumerate(L): f.write(struct.pack('<8I',0x0A324655,0x9E5D5157,0x2000,a,256,i,len(L),0xE48BFF59)+bytes(m[a])+bytes(220)+struct.pack('<I',0x0AB16F30))
print('%d blocks, %d KB of program'%(len(L),len(L)//4))
