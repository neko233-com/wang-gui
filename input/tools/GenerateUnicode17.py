#!/usr/bin/env python3
"""Maintainer-only deterministic generator from exact official Unicode17 files.
No network. Source runtime uses generated Wang literal, not Python or ICU.
Run with input directory and output directory; never silently accept new data.
"""
import hashlib, json, pathlib, sys, bisect

EXPECTED={
 'GraphemeBreakProperty.txt':'d6b51d1d2ae5c33b451b7ed994b48f1f4dc62b2272a5831e7fd418514a6bae89',
 'DerivedCoreProperties.txt':'24c7fed1195c482faaefd5c1e7eb821c5ee1fb6de07ecdbaa64b56a99da22c08',
 'emoji-data.txt':'2cb2bb9455cda83e8481541ecf5b6dfda66a3bb89efa3fa7c5297eccf607b72b',
 'GraphemeBreakTest.txt':'e2d134d2c52919bace503ebb6a551c1855fe1a1faec18478c78fff254a1793ec',
 'UNICODE-LICENSE.txt':'e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96',
}
GCB={'Other':0,'CR':1,'LF':2,'Control':3,'L':4,'V':5,'T':6,'LV':7,'LVT':8,'Extend':9,'ZWJ':10,'SpacingMark':11,'Prepend':12,'Regional_Indicator':13}
INCB={'None':0,'Consonant':16,'Extend':32,'Linker':48}

def digest(data):return hashlib.sha256(data).hexdigest()
def read(src,name):
    p=src/name; assert p.is_file() and not p.is_symlink() and p.stat().st_size<=3_000_000
    data=p.read_bytes();assert digest(data)==EXPECTED[name],name
    return data.decode('utf-8')
def bounds(token):
    p=token.split('..');assert len(p) in (1,2)
    a,b=int(p[0],16),int(p[-1],16);assert 0<=a<=b<=0x10ffff
    return a,b

def ranges(text,kind):
    out=[]
    for line in text.splitlines():
        raw=line.split('#',1)[0].strip()
        if not raw:continue
        p=[x.strip() for x in raw.split(';')]
        if kind=='gcb':
            assert len(p)==2 and p[1] in GCB; value=GCB[p[1]]
        elif kind=='incb':
            if len(p)!=3 or p[1]!='InCB':continue
            assert p[2] in INCB;value=INCB[p[2]]
        else:
            if len(p)!=2 or p[1]!='Extended_Pictographic':continue
            value=64
        a,b=bounds(p[0]);assert value!=0
        out.append((a,b,value))
    out.sort();assert out and all(x[1]<y[0] for x,y in zip(out,out[1:])),kind
    return out

def combine(sources):
    # Verify all omitted Hangul syllables are precisely the normative LV/LVT
    # formula; no independent InCB/EP flags hidden by elision.
    points={0,0x110000,0xac00,0xd7a4}
    for rows in sources:
        for a,b,_ in rows:points.update((a,b+1))
    positions=sorted(points);starts=[[a for a,b,v in t] for t in sources]
    def at(i,p):
        j=bisect.bisect_right(starts[i],p)-1
        if j>=0 and p<=sources[i][j][1]:return sources[i][j][2]
        return 0
    for cp in range(128):
        expected=1 if cp==13 else 2 if cp==10 else 3 if cp<32 or cp==127 else 0
        assert at(0,cp)==expected and not at(1,cp) and not at(2,cp)
    for cp in range(0xac00,0xd7a4):
        assert at(0,cp)==(7 if (cp-0xac00)%28==0 else 8) and not at(1,cp) and not at(2,cp)
    out=[]
    for a,end in zip(positions,positions[1:]):
        b=end-1
        if 0xac00<=a<=0xd7a3:continue
        code=at(0,a)|at(1,a)|at(2,a)
        if not code:continue
        assert 0<code<128 and code==at(0,b)|at(1,b)|at(2,b)
        if out and out[-1][1]+1==a and out[-1][2]==code:out[-1]=(out[-1][0],b,code)
        else:out.append((a,b,code))
    assert all(x[1]<y[0] for x,y in zip(out,out[1:]))
    return out

def fixture(text):
    cases=[]
    for line in text.splitlines():
        row=line.split('#',1)[0].strip()
        if not row:continue
        tokens=row.split();assert tokens[0]==tokens[-1]=='÷' and len(tokens)%2==1
        data=bytearray();units=0;byte_offsets=[];utf16_offsets=[]
        for i,x in enumerate(tokens):
            if i%2==0:
                assert x in ('÷','×')
                if x=='÷':byte_offsets.append(len(data));utf16_offsets.append(units)
            else:
                cp=int(x,16);assert 0<=cp<=0x10ffff and not 0xd800<=cp<=0xdfff
                data+=chr(cp).encode('utf-8');units+=1 if cp<0x10000 else 2
        cases.append((bytes(data).hex(),byte_offsets,utf16_offsets))
    assert len(cases)==766
    return cases

def main():
    if len(sys.argv)!=3:raise SystemExit(__doc__)
    src,out=map(pathlib.Path,sys.argv[1:]);out.mkdir(exist_ok=True)
    texts={name:read(src,name) for name in EXPECTED}
    rows=combine((ranges(texts['GraphemeBreakProperty.txt'],'gcb'),ranges(texts['DerivedCoreProperties.txt'],'incb'),ranges(texts['emoji-data.txt'],'ep')))
    packed=b''.join(a.to_bytes(3,'little')+b.to_bytes(3,'little')+bytes([v]) for a,b,v in rows)
    assert len(packed)==len(rows)*7 and len(rows)<4096
    literal=packed.hex(); chunks=[literal[i:i+140] for i in range(0,len(literal),140)]
    # One literal joined at generation time, no runtime concatenation tree.
    generated='''// Generated from exact Unicode17 UCD. See UNICODE-LICENSE.txt and provenance.\n// 7-byte rows: start LE24, end LE24, GCB bits0..3/InCB bits4..5/EP bit6.\npub fn RangeCount()->int32{return %d;}\npub fn PackedRanges()->bytes{return Crypto.HexDecodeBytes("%s");}\n'''%(len(rows),literal)
    (out/'GraphemeData.wang').write_text(generated,encoding='utf-8',newline='\n')
    cases=fixture(texts['GraphemeBreakTest.txt'])
    head='''// Generated exact Unicode17 conformance cases, all 766. Not a runtime receipt.\n// Unicode license/provenance in this package.\nimport "../src/Grapheme.wang" as Grapheme;\nfn Check(segmenter:Grapheme.Segmenter,hex:string,expectedBytes:[int32],expectedUtf16:[int32]){\n    const raw=Crypto.HexDecodeBytes(hex);const actual=segmenter.SegmentBytes(raw,4096,4097);\n    Assert(actual.IsValid());AssertEq(actual.BoundaryCount(),expectedBytes.Len());\n    AssertEq(actual.BoundaryCount(),expectedUtf16.Len());\n    for i in 0..expectedBytes.Len(){AssertEq(actual.ByteAt(i),expectedBytes.Get(i));AssertEq(actual.Utf16At(i),expectedUtf16.Get(i));}\n}\n'''
    parts=[head]
    for batch in range(0,len(cases),24):
        parts.append(f'@Test\nfn Unicode17Cases{batch//24:02d}(){{\n    const segmenter=Grapheme.Create();\n')
        for hex_,a,b in cases[batch:batch+24]:parts.append('    Check(segmenter,"%s",[%s],[%s]);\n'%(hex_,','.join(map(str,a)),','.join(map(str,b))))
        parts.append('}\n')
    (out/'GraphemeConformance.test.wang').write_text(''.join(parts),encoding='utf-8',newline='\n')
    (out/'UNICODE-LICENSE.txt').write_bytes((src/'UNICODE-LICENSE.txt').read_bytes())
    manifest={'unicode':'17.0.0','uax29_revision':47,'source_sha256':EXPECTED,'packed_rows':len(rows),'packed_bytes':len(packed),'packed_sha256':digest(packed),'conformance_cases':len(cases),'generated_sha256':{n:digest((out/n).read_bytes()) for n in ['GraphemeData.wang','GraphemeConformance.test.wang','UNICODE-LICENSE.txt']}}
    (out/'UNICODE-PROVENANCE.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps(manifest,sort_keys=True))
if __name__=='__main__':main()
