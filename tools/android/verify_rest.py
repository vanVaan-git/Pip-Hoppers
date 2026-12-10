import struct, zipfile, hashlib, zlib, sys
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
apk = open(sys.argv[1],'rb').read()
z = zipfile.ZipFile(sys.argv[1]); assert z.testzip() is None; print('zip ok')
for i in z.infolist():
    if i.filename in ('resources.arsc',): 
        off = i.header_offset + 30 + len(i.filename) + len(apk[i.header_offset+28:i.header_offset+30] and b'')  # placeholder
        n,e = struct.unpack_from('<HH', apk, i.header_offset+26); off = i.header_offset+30+n+e
        print('arsc data offset', off, 'aligned4', off%4==0, 'stored', i.compress_type==0)

# ---- axml -> text
x=z.read('AndroidManifest.xml')
t,hs,sz=struct.unpack_from('<HHI',x,0); assert t==3 and sz==len(x)
o=8; strs=[]; resids=[]
out=[]; depth=0
while o<len(x):
    t,hs,sz=struct.unpack_from('<HHI',x,o)
    if t==1:
        cnt,_,fl,ss,_=struct.unpack_from('<IIIII',x,o+8)
        for i in range(cnt):
            so_=o+ss+u2 if False else None
            off=struct.unpack_from('<I',x,o+hs+4*i)[0]; p=o+ss+off; l=struct.unpack_from('<H',x,p)[0]
            strs.append(x[p+2:p+2+2*l].decode('utf-16-le'))
    elif t==0x180: resids=list(struct.unpack_from('<%dI'%((sz-8)//4),x,o+8))
    elif t==0x102:
        ns,nm_,ast,asz,ac=struct.unpack_from('<IIHHH',x,o+16)
        attrs=[]
        for i in range(ac):
            a_ns,a_n,raw,vs,_,dt,dv=struct.unpack_from('<IIIHBBI',x,o+16+ast+20*i)
            nmx=strs[a_n]+('[%x]'%resids[a_n] if a_n<len(resids) else '')
            val=strs[dv] if dt==3 else ('@%08x'%dv if dt==1 else (hex(dv) if dt in(0x11,0x12) else dv))
            attrs.append(f'{nmx}={val!r}')
        out.append('  '*depth+'<'+strs[nm_]+' '+' '.join(attrs)+'>'); depth+=1
    elif t==0x103: depth-=1
    o+=sz
print('\n'.join(out))
assert len(resids)==11 and all(strs[i] for i in range(len(resids)))

# ---- arsc
a=z.read('resources.arsc'); t,hs,sz,pc=struct.unpack_from('<HHII',a,0); assert t==2 and sz==len(a) and pc==1
o=hs; chunks=[]
while o<len(a):
    t,hs,sz=struct.unpack_from('<HHI',a,o); chunks.append((hex(t),sz)); 
    if t==0x200:
        po=o+hs
        while po<o+sz:
            t2,h2,s2=struct.unpack_from('<HHI',a,po); chunks.append(('  '+hex(t2),s2)); po+=s2
        assert po==o+sz
    o+=sz
assert o==len(a); print('arsc chunks',chunks)

# ---- v2 signature
eocd=apk.rfind(b'PK\x05\x06'); cdo=struct.unpack_from('<I',apk,eocd+16)[0]
assert apk[cdo-16:cdo]==b'APK Sig Block 42'
bs=struct.unpack_from('<Q',apk,cdo-24)[0]; bstart=cdo-bs-8
assert struct.unpack_from('<Q',apk,bstart)[0]==bs
p=bstart+8; plen,pid=struct.unpack_from('<QI',apk,p); assert pid==0x7109871a
v=apk[p+12:p+8+plen]
def rd(b,o): l=struct.unpack_from('<I',b,o)[0]; return b[o+4:o+4+l],o+4+l
signers,_=rd(v,0); signer,_=rd(signers,0)
sd,o2=rd(signer,0); sigs,o2=rd(signer,o2); pub,o2=rd(signer,o2)
digs,o3=rd(sd,0); certs,o3=rd(sd,o3); dg,_=rd(digs,0); alg=struct.unpack_from('<I',dg,0)[0]; dgv,_=rd(dg,4)
cert,_=rd(certs,0); c=x509.load_der_x509_certificate(cert)
sg,_=rd(sigs,0); salg=struct.unpack_from('<I',sg,0)[0]; sgv,_=rd(sg,4)
c.public_key().verify(sgv,sd,padding.PKCS1v15(),hashes.SHA256())
e=bytearray(apk[eocd:]); struct.pack_into('<I',e,16,bstart)
def cd_(parts):
    ch=[]
    for q in parts:
        for i in range(0,len(q),1<<20):
            cc=q[i:i+(1<<20)]; ch.append(hashlib.sha256(b'\xa5'+struct.pack('<I',len(cc))+cc).digest())
    return hashlib.sha256(b'\x5a'+struct.pack('<I',len(ch))+b''.join(ch)).digest()
assert cd_([apk[:bstart],apk[cdo:eocd],bytes(e)])==dgv
print('v2 signature ok, alg',hex(alg), 'cert', c.subject.rfc4514_string(), 'sha256', hashlib.sha256(cert).hexdigest()[:16])
