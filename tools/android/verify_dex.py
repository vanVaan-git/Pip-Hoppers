import struct, zipfile, hashlib, zlib, sys
d = zipfile.ZipFile(sys.argv[1]).read('classes.dex')
assert d[:8]==b'dex\n035\0'; assert struct.unpack_from('<I',d,8)[0]==zlib.adler32(d[12:])&0xffffffff; assert d[12:32]==hashlib.sha1(d[32:]).digest()
u=lambda o: struct.unpack_from('<I',d,o)[0]
def uleb(o):
    r=s=0
    while True:
        b=d[o];o+=1;r|=(b&0x7f)<<s;s+=7
        if not b&0x80: return r,o
ns,so,nt,to,np_,po,nf,fo,nm,mo,nc,co=[u(56+4*i) for i in range(12)]
assert u(32)==len(d)
S=[]
for i in range(ns):
    o=u(so+4*i); l,o=uleb(o); S.append(d[o:o+l].decode()); assert d[o+l]==0
assert S==sorted(S) and len(set(S))==len(S)
T=[S[u(to+4*i)] for i in range(nt)]; assert [u(to+4*i) for i in range(nt)]==sorted(set(u(to+4*i) for i in range(nt)))
def tl(o): return [] if not o else [T[struct.unpack_from('<H',d,o+4+2*k)[0]] for k in range(u(o))]
P=[]; pk=[]
for i in range(np_):
    sh,rt,pl=struct.unpack_from('<III',d,po+12*i); ps=tl(pl); P.append((S[sh],T[rt],ps)); pk.append((rt,[T.index(x) for x in ps]))
    g=lambda t:'L' if t[0] in 'L[' else t; assert S[sh]==g(T[rt])+''.join(map(g,ps))
assert pk==sorted(pk)
F=[];fk=[]
for i in range(nf):
    c,t,n=struct.unpack_from('<HHI',d,fo+8*i); F.append((T[c],S[n],T[t])); fk.append((c,n,t))
assert fk==sorted(fk) and len(set(fk))==len(fk)
M=[];mk=[]
for i in range(nm):
    c,p,n=struct.unpack_from('<HHI',d,mo+8*i); M.append((T[c],S[n],P[p])); mk.append((c,n,p))
assert mk==sorted(mk) and len(set(mk))==len(mk)
# map: sorted, header first, contiguous coverage of data with zero padding
mp=u(52); items=[struct.unpack_from('<HHII',d,mp+4+12*k) for k in range(u(mp))]
offs=[x[3] for x in items]; assert offs==sorted(offs) and items[0][0]==0 and items[-1][0]==0x1000
KNOWN={'Ljava/lang/Object;':[], 'Landroid/app/Activity;':['Landroid/content/Context;','Ljava/lang/Object;'],
       'Landroid/webkit/WebView;':['Landroid/view/View;','Ljava/lang/Object;']}
classes={}
for ci in range(nc):
    cls,acc,sup,itf,src,ann,cdo,sv=struct.unpack_from('<8I',d,co+32*ci)
    classes[T[cls]]=(T[sup],tl(itf),ann,cdo)
def supers(t):
    if t in classes: s,i,_,_=classes[t]; return [s]+i+supers(s)
    return KNOWN.get(t,['Ljava/lang/Object;'])
def assignable(h,w):
    if h==w: return True
    if h=='zero': return w[0] in 'L[' or w in 'IZF'
    if h=='int': return w in 'IZ'
    if h=='float': return w=='F'
    if h is None or h.startswith('uninit') or h=='conflict': return False
    if w=='Ljava/lang/Object;': return h[0] in 'L['
    if w in ('Landroid/hardware/SensorEventListener;','Landroid/webkit/ValueCallback;'): return h[0]=='L'   # interfaces: loose like ART
    return w in supers(h)
def merge(a,b):
    if a==b: return a
    if a is None or b is None: return 'conflict'
    if {a,b}<= {'zero','int'}: return 'int'
    if 'zero' in (a,b): o=b if a=='zero' else a; return o if o[0] in 'L[' else 'conflict'
    if a[0]=='L' and b[0]=='L':
        if assignable(a,b): return b
        if assignable(b,a): return a
    return 'conflict'
total=0
for cname,(sup,ifs,ann,cdo) in classes.items():
    print('class',cname,'extends',sup,'implements',ifs)
    if ann:
        cao,fsz,msz,psz=struct.unpack_from('<4I',d,ann); prev=-1
        for k in range(msz):
            mi,aso=struct.unpack_from('<II',d,ann+16+8*k); assert mi>prev and M[mi][0]==cname; prev=mi
            ai=u(aso+4); ti,_=uleb(ai+1); print('   @%s on %s (visibility %d)'%(T[ti].split('/')[-1],M[mi][1],d[ai]))
    o=cdo; sf,o=uleb(o); inf,o=uleb(o); dm,o=uleb(o); vm,o=uleb(o); idx=0
    for k in range(inf):
        df,o=uleb(o); a,o=uleb(o); idx+=df; assert F[idx][0]==cname
    for grp,count in (('direct',dm),('virtual',vm)):
        idx=0
        for k in range(count):
            df,o=uleb(o); acc,o=uleb(o); cof,o=uleb(o); idx+=df
            c,n,(sh,ret,ps)=M[idx]; assert c==cname
            static=bool(acc&8)
            if grp=='direct': assert n=='<init>' or static
            regs,ins,outs,tries,dbg,isz=struct.unpack_from('<HHHHII',d,cof)
            assert ins==len(ps)+(0 if static else 1),(n,ins)
            w=struct.unpack_from('<%dH'%isz,d,cof+16)
            # tries/handlers
            handlers=[]
            if tries:
                tb=cof+16+2*isz+(2 if isz%2 else 0); hb=tb+8*tries
                for t in range(tries):
                    st,cnt,ho=struct.unpack_from('<IHH',d,tb+8*t)
                    sz=d[hb+ho]; assert sz==0; addr,_=uleb(hb+ho+1)
                    handlers.append((st,st+cnt,addr))
            init=[None]*regs; base=regs-ins
            if not static: init[base]=cname if n!='<init>' else cname
            for j,p in enumerate(ps): init[base+(0 if static else 1)+j]={'I':'int','Z':'int','F':'float'}.get(p,p)
            # decode instruction lengths
            def size(op): return {0x6e:3,0x6f:3,0x70:3,0x71:3,0x22:2,0x1f:2,0x1a:2,0x13:2,0x38:2,0x39:2,0x44:2,
                                  0x52:2,0x54:2,0x55:2,0x59:2,0x5b:2,0x5c:2,0x12:1,0x0c:1,0x0a:1,0x0e:1,0x0f:1,0x11:1}[op]
            starts=set(); pc=0
            while pc<isz: starts.add(pc); pc+=size(w[pc]&0xff)
            assert pc==isz
            for (s,e,h) in handlers: assert s in starts and (e in starts or e==isz) and h in starts
            state={0:(init,None)}; work=[0]; maxout=0; seen=0
            while work:
                pc=work.pop(); R,last=state[pc]; R=list(R); seen+=1; assert seen<5000
                op=w[pc]&0xff; nxt=[pc+size(op)]; res=None; throws=True
                def need(r,t):
                    assert r<regs, (n,pc,'reg out of range')
                    assert assignable(R[r],t),(cname,n,pc,'v%d is %s, need %s'%(r,R[r],t))
                if op in (0x6e,0x6f,0x70,0x71):
                    A=w[pc]>>12; rl=[w[pc+2]&15,(w[pc+2]>>4)&15,(w[pc+2]>>8)&15,(w[pc+2]>>12)&15,(w[pc]>>8)&15][:A]
                    mc,mn,(_,mr_,mp)=M[w[pc+1]]; maxout=max(maxout,A)
                    args=rl if op==0x71 else rl[1:]
                    assert len(args)==len(mp),(n,mn)
                    if op!=0x71:
                        if mn=='<init>':
                            assert R[rl[0]] in ('uninit:'+mc, cname if n=='<init>' else '#'),(n,R[rl[0]])
                            R[rl[0]]=mc if R[rl[0]].startswith('uninit') else R[rl[0]]
                        else: need(rl[0],mc)
                    for r,t in zip(args,mp): need(r,t)
                    res=mr_
                elif op==0x0c: assert last and last[0] in 'L[',(n,pc,last); R[w[pc]>>8]=last; throws=False
                elif op==0x0a: assert last in('Z','I','F'),(n,last); R[w[pc]>>8]='int'; throws=False
                elif op==0x22: R[w[pc]>>8]='uninit:'+T[w[pc+1]]
                elif op==0x1f: need(w[pc]>>8,'Ljava/lang/Object;'); R[w[pc]>>8]=T[w[pc+1]]
                elif op==0x1a: R[w[pc]>>8]='Ljava/lang/String;'
                elif op==0x12: R[(w[pc]>>8)&15]='zero' if (w[pc]>>12)==0 else 'int'; throws=False
                elif op==0x13: R[w[pc]>>8]='zero' if w[pc+1]==0 else 'int'; throws=False
                elif op in (0x38,0x39):
                    r=w[pc]>>8; assert R[r] and (R[r][0] in 'L[' or R[r] in ('zero','int')),(n,R[r])
                    off=w[pc+1]-0x10000 if w[pc+1]&0x8000 else w[pc+1]; nxt.append(pc+off); throws=False
                elif op in (0x52,0x54,0x55,0x59,0x5b,0x5c):
                    A=(w[pc]>>8)&15; B=w[pc]>>12; fc,fn,ft=F[w[pc+1]]; need(B,fc)
                    kind={0x52:'p',0x54:'o',0x55:'b',0x59:'p',0x5b:'o',0x5c:'b'}[op]
                    if kind=='o': assert ft[0] in 'L['
                    elif kind=='b': assert ft=='Z'
                    else: assert ft in 'IF'
                    if op in (0x52,0x54,0x55): R[A]={'F':'float','Z':'int','I':'int'}.get(ft,ft)
                    else: need(A,ft)
                elif op==0x44:
                    A=w[pc]>>8; B=w[pc+1]&255; C=w[pc+1]>>8; assert R[B]=='[F' and R[C] in('int','zero'); R[A]='float'
                elif op==0x0e: assert ret=='V'; nxt=[]; throws=False
                elif op==0x0f: need(w[pc]>>8, ret); nxt=[]; throws=False
                elif op==0x11: need(w[pc]>>8, ret); nxt=[]; throws=False
                else: raise Exception('op %x'%op)
                targets=[(x,R,res) for x in nxt]
                if throws:
                    for (s,e,h) in handlers:
                        if s<=pc<e: targets.append((h,state[pc][0],None))
                for (x,RR,ls) in targets:
                    assert x in starts,(n,'bad target',x)
                    if x not in state: state[x]=(RR,ls); work.append(x)
                    else:
                        old,ol=state[x]; mg=[merge(a,b) for a,b in zip(old,RR)]
                        if mg!=old or ol!=ls: state[x]=(mg, ls if ol==ls else None); work.append(x)
            assert outs>=maxout,(n,outs,maxout)
            total+=1
            print('   ok %-7s %-18s regs=%d ins=%d outs=%d words=%d tries=%d'%(grp,n,regs,ins,outs,isz,tries))
print('dex verified: %d methods, %d bytes'%(total,len(d)))
