import re, sys
XOR=0x5A
pref=b"GOCTF{"
sig=bytes([c^XOR for c in pref])   # b'\x0f(;<\x19\x0e\x1c!'
data=open(sys.argv[1],'rb').read()
hits=[]
i=0
while True:
    j=data.find(sig,i)
    if j<0: break
    chunk=data[j:j+256]
    pt=bytes([b^XOR for b in chunk])
    m=re.search(rb'GOCTF\{[^}\r\n]{0,120}\}', pt)
    if m: 
        print(m.group(0).decode()); sys.exit(0)
    i=j+1
print("Не нашли флаг по XOR-префиксу.")
