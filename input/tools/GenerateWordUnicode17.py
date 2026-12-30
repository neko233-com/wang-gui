#!/usr/bin/env python3
"""Maintainer-only exact Unicode17 word property/test generation, no network/runtime."""
import hashlib,json,pathlib,sys,bisect
EXPECTED={'WordBreakProperty.txt':'72274cac1e6b919507db35655c3e175aa27274668a1ece95c28d2069f2ad9852','WordBreakTest.txt':'1de23a75f37904abc7d206239ee8d34f8fdf0fb4ab32a7174dfbabbde25419b2','emoji-data.txt':'2cb2bb9455cda83e8481541ecf5b6dfda66a3bb89efa3fa7c5297eccf607b72b','UNICODE-LICENSE.txt':'e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96'}
WB={'CR':1,'LF':2,'Newline':3,'Extend':4,'Format':5,'ZWJ':6,'WSegSpace':7,'ALetter':8,'Hebrew_Letter':9,'Numeric':10,'Katakana':11,'ExtendNumLet':12,'MidLetter':13,'MidNum':14,'MidNumLet':15,'Single_Quote':16,'Double_Quote':17,'Regional_Indicator':18}
def digest(b):return hashlib.sha256(b).hexdigest()
def read(src,name):
 p=src/name;assert p.is_file() and not p.is_symlink() and p.stat().st_size<=1000000
 b=p.read_bytes();assert digest(b)==EXPECTED[name],name;return b.decode('utf8')
def ranges(text,ep=False):
 out=[]
 for line in text.splitlines():
  s=line.split('#',1)[0].strip()
  if not s:continue
  a,k=[x.strip() for x in s.split(';')]
  if ep and k!='Extended_Pictographic':continue
  ends=a.split('..');assert len(ends)<=2
  lo,hi=int(ends[0],16),int(ends[-1],16);assert 0<=lo<=hi<=0x10ffff
  out.append((lo,hi,32 if ep else WB[k]))
 out.sort();assert all(x[1]<y[0] for x,y in zip(out,out[1:]));return out
def lookup(rows):
 starts=[r[0] for r in rows]
 def get(cp):
  i=bisect.bisect_right(starts,cp)-1
  return rows[i][2] if i>=0 and cp<=rows[i][1] else 0
 return get
def merge(wb,ep):
 getw,gete=lookup(wb),lookup(ep);points=sorted({0,0x110000}|{p for row in wb+ep for p in (row[0],row[1]+1)})
 out=[]
 for a,b in zip(points,points[1:]):
  v=getw(a)|gete(a);assert v==getw(b-1)|gete(b-1)
  if not v:continue
  if out and out[-1][1]+1==a and out[-1][2]==v:out[-1]=(out[-1][0],b-1,v)
  else:out.append((a,b-1,v))
 assert len(out)<4096 and all(x[1]<y[0] for x,y in zip(out,out[1:]));return out
def fixtures(text):
 cases=[]
 for line in text.splitlines():
  row=line.split('#',1)[0].strip()
  if not row:continue
  ts=row.split();assert ts[0]==ts[-1]=='÷' and len(ts)%2==1
  cp=[];bo=[];uo=[];pos=units=0
  for i,x in enumerate(ts):
   if i%2==0:
    assert x in ('÷','×')
    if x=='÷':bo.append(pos);uo.append(units)
   else:
    n=int(x,16);assert 0<=n<=0x10ffff and not 0xd800<=n<=0xdfff
    cp.append(n);pos+=len(chr(n).encode());units+=1 if n<0x10000 else 2
  cases.append((cp,bo,uo))
 assert len(cases)==1944
 return cases
# Independent maintainer codepoint oracle using direct official ranges and significant
# context, no Wang segmenter. Algorithm implemented from normative rule relationships.
def oracle(cps,getw,gete):
 kinds=[getw(cp) for cp in cps];ep=[bool(gete(cp)) for cp in cps]
 def ignore(x):return x in (4,5,6)
 def nl(x):return x in (1,2,3)
 def ah(x):return x in (8,9)
 def ml(x):return x in (13,15,16)
 def mn(x):return x in (14,15,16)
 def no(prev,cur,ce,sig,older,nxt,odd):
  if prev==1 and cur==2:return True
  if nl(prev) or nl(cur):return False
  if prev==6 and ce:return True
  if prev==7 and cur==7:return True
  if ignore(cur):return True
  if ah(sig) and ah(cur):return True
  if ah(sig) and ml(cur) and ah(nxt):return True
  if ah(older) and ml(sig) and ah(cur):return True
  if sig==9 and cur==16:return True
  if sig==9 and cur==17 and nxt==9:return True
  if older==9 and sig==17 and cur==9:return True
  if sig==10 and cur==10:return True
  if ah(sig) and cur==10:return True
  if sig==10 and ah(cur):return True
  if older==10 and mn(sig) and cur==10:return True
  if sig==10 and mn(cur) and nxt==10:return True
  if sig==11 and cur==11:return True
  if sig in (8,9,10,11,12) and cur==12:return True
  if sig==12 and cur in (8,9,10,11):return True
  return sig==18 and cur==18 and odd
 breaks=[0];prev=sig=older=-1;odd=False;pos=units=0;u=[0]
 for i,cur in enumerate(kinds):
  nxt=-1
  if cur in (13,14,15,16,17):
   for j in range(i+1,len(kinds)):
    k=kinds[j]
    if not ignore(k):nxt=k;break
  if i and not no(prev,cur,ep[i],sig,older,nxt,odd):breaks.append(pos);u.append(units)
  if ignore(cur):
   if not i or nl(prev):older=-1;sig=0;odd=False
  else:
   odd=(not odd) if cur==18 and sig==18 else cur==18
   older,sig=sig,cur
  prev=cur;pos+=len(chr(cps[i]).encode());units+=1 if cps[i]<0x10000 else 2
 if cps:breaks.append(pos);u.append(units)
 return breaks,u
def main():
 src,out=map(pathlib.Path,sys.argv[1:]);out.mkdir(exist_ok=True)
 texts={n:read(src,n) for n in EXPECTED};wb=ranges(texts['WordBreakProperty.txt']);ep=ranges(texts['emoji-data.txt'],True);rows=merge(wb,ep)
 packed=b''.join(a.to_bytes(3,'little')+b.to_bytes(3,'little')+bytes([v]) for a,b,v in rows)
 (out/'WordData.wang').write_text('// Exact official Unicode17 Word_Break + Extended_Pictographic; see UNICODE-LICENSE and provenance.\n// 7-byte rows: start LE24, end LE24, low5 WB / bit5 EP.\npub fn RangeCount()->int32{return %d;}\npub fn PackedRanges()->bytes{return Crypto.HexDecodeBytes("%s");}\n'%(len(rows),packed.hex()),encoding='utf8')
 cases=fixtures(texts['WordBreakTest.txt']);getw,gete=lookup(wb),lookup(ep)
 errors=[]
 for cp,b,u in cases:
  got=oracle(cp,getw,gete)
  if got!=(b,u):errors.append(([hex(x) for x in cp],b,u,got))
 if errors:
  print('oracle failures',len(errors),errors[:10]);raise SystemExit(1)
 head='''// Generated exact Unicode17 WordBreakTest vectors, all 1944; see license/provenance.
import "../src/WordBoundary.wang" as WordBoundary;
fn Check(segmenter:WordBoundary.Segmenter,hex:string,expectedBytes:[int32],expectedUtf16:[int32]){
    const actual=segmenter.SegmentBytes(Crypto.HexDecodeBytes(hex),4096,4097);
    Assert(actual.IsValid());AssertEq(actual.BoundaryCount(),expectedBytes.Len());AssertEq(actual.BoundaryCount(),expectedUtf16.Len());
    for i in 0..expectedBytes.Len(){AssertEq(actual.ByteAt(i),expectedBytes.Get(i));AssertEq(actual.Utf16At(i),expectedUtf16.Get(i));}
}
'''
 parts=[head]
 for batch in range(0,len(cases),24):
  parts.append(f'@Test\nfn Unicode17Words{batch//24:02d}(){{\n    const segmenter=WordBoundary.Create();\n')
  for cp,b,u in cases[batch:batch+24]:parts.append('    Check(segmenter,"%s",[%s],[%s]);\n'%(''.join(chr(x) for x in cp).encode().hex(),','.join(map(str,b)),','.join(map(str,u))))
  parts.append('}\n')
 (out/'WordConformance.test.wang').write_text(''.join(parts),encoding='utf8')
 prov={'unicode':'17.0.0','uax29_revision':47,'conformance_cases':len(cases),'packed_rows':len(rows),'packed_bytes':len(packed),'packed_sha256':digest(packed),'source_sha256':EXPECTED,'generated_sha256':{k:digest((out/k).read_bytes()) for k in ['WordData.wang','WordConformance.test.wang']},'reference':'https://www.unicode.org/reports/tr29/tr29-47.html','oracle_full_official_vectors':'pass','generator_sha256':digest(pathlib.Path(__file__).read_bytes()),'source_urls':{'WordBreakProperty.txt':'https://www.unicode.org/Public/17.0.0/ucd/auxiliary/WordBreakProperty.txt','WordBreakTest.txt':'https://www.unicode.org/Public/17.0.0/ucd/auxiliary/WordBreakTest.txt','emoji-data.txt':'https://www.unicode.org/Public/17.0.0/ucd/emoji/emoji-data.txt','UNICODE-LICENSE.txt':'existing pinned input/UNICODE-LICENSE.txt'}}
 (out/'WORD-UNICODE-PROVENANCE.json').write_text(json.dumps(prov,sort_keys=True,indent=2)+'\n')
 print('exact official word oracle',len(cases),'rows',len(rows),'bytes',len(packed))
if __name__=='__main__':main()
