"""Prepare verbatim passages using section indices in the pinned API responses."""
from pathlib import Path
import json, re, hashlib, csv, shutil
from collections import defaultdict
from bs4 import BeautifulSoup, Tag, NavigableString, Comment
import tiktoken

root = Path(__file__).resolve().parent
old = root/'frozen_v1'
new = root/'frozen_v2'
main = root/'results/main'
read = lambda p: json.loads(p.read_text())
def write(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2)+'\n')
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
enc = tiktoken.get_encoding('o200k_base')
tokens = lambda s: len(enc.encode_ordinary(s))
norm = lambda s: ' '.join(s.split())
mapping = read(old/'00-passage-map.json')['passages']
# Index 0 denotes the lead. All other indices are one-based API section indices.
indexes = {'en':[0,1,2,3,4,5,6,7,8,10,17,16,18,21,27,13,19,11,12,14,15,20,22],
           'bn':[0,1,[2,3],4,5,6,7,8,9,10,11,13,39,38,40,43,[],50,35,41,14,15,16,list(range(17,35)),36,37,44],
           'ur':[*range(15),17,15,16,18,19]}
excluded={'en':{26,28,29,30,31},'bn':{49,*range(51,57)},'ur':{20,21}}
manifest_map={}
stats=[]
triples=defaultdict(int)
for lang, ix in indexes.items():
    pinned=next((root/'sources/raw').glob(lang+'-*.json'))
    data=read(pinned)['parse']
    assert str(data['revid'])==pinned.stem.split('-')[1]
    sections=data['sections']
    names=['Lead and infobox']+[s['line'] for s in sections]
    labels=list(dict.fromkeys(s['section'] for p in mapping if p['edition']==lang for s in p['sections']))
    assert len(labels)==len(ix)
    resolved={label: v if isinstance(v,list) else [v] for label,v in zip(labels,ix)}
    manifest_map[lang]={label:[{'index':i,'heading':names[i]} for i in vals] for label,vals in resolved.items()}
    soup=BeautifulSoup(data['text'],'html.parser')
    for elem in soup.select('style,script,.toc,.mw-editsection,.navbox,.vertical-navbox,.hatnote,.shortdescription,.metadata,.noprint,sup.reference,.mw-cite-backlink,.mw-empty-elt,.sidebar,.sistersitebox'):
        elem.decompose()
    phonetics={m for e in soup.select(".IPA") for m in re.findall(r"\[[^\]]+\]",e.get_text())}
    anchors={s['anchor']:i for i,s in enumerate(sections,1)}
    groups=defaultdict(list)
    current=0
    visited=[]
    buf=[]
    def flush():
        line=norm(''.join(buf))
        buf.clear()
        if line and current not in excluded[lang]:
            groups[current].append(line)
    def walk(node, active=False):
        global current
        if isinstance(node,Comment):return
        if isinstance(node,NavigableString):
            if active:buf.append(str(node))
            return
        if node.name in ('h2','h3','h4','h5','h6'):
            flush()
            key=node.get('id') or (node.select_one('[id]') or {}).get('id')
            if key in anchors:
                current=anchors[key]
                visited.append(current)
                if current not in excluded[lang]:groups[current].append(norm(node.get_text()))
            return
        block=node.name in ('p','li','th','td','figcaption','caption','dt','dd','blockquote') or 'thumbcaption' in node.get('class',[])
        if block:flush()
        if node.name=='br':flush()
        for child in node.children:walk(child,active or block)
        if block:flush()
    walk(soup)
    flush()
    assert visited==list(range(1,len(names))), (lang, set(range(1,len(names)))-set(visited))
    full=[data['title']]+[line for lines in groups.values() for line in lines]
    (root/'sources'/f'{lang}.txt').write_text('\n'.join(full)+'\n')
    source_lines=set(full)
    for p in mapping:
        if p['edition']!=lang:continue
        chosen=sorted({i for s in p['sections'] for i in resolved[s['section']]})
        seen=set()
        lines=[data['title']]
        for i in chosen:
            for line in groups[i]:
                if len(line)>40 and line in seen:continue
                lines.append(line)
                seen.add(line)
        assert all(line in source_lines for line in lines)
        long=[x for x in lines if len(x)>40]
        assert len(long)==len(set(long))
        assert not any(t not in phonetics for x in lines for t in re.findall(r'\[[^\]]+\]',x)), (p['file'],'bracket')
        output=new/p['file']
        content='\n'.join(lines)+'\n'
        output.write_text(content)
        words=content.split()
        n=tokens(content)
        triples[p['question']]+=n
        stats.append([p['question'],lang,len(words),tokens((old/p['file']).read_text()),n,digest(output),' '.join(words[:12]),' '.join(words[-12:])])
write(new/'passage_section_map.json',manifest_map)
quality=['# Passage quality','', 'Old token counts use the frozen v1 files. Repeated long blocks retain their first occurrence.','', '| Question | Edition | Words | Old tokens | New tokens | SHA256 | First 12 words | Last 12 words |','|---|---|---:|---:|---:|---|---|---|']
quality += ['| '+' | '.join(map(str,row))+' |' for row in sorted(stats)]
quality+=['','## R2 passage token sums','']+[f'- {q} {v}' for q,v in sorted(triples.items())]
(new/'passages/QUALITY.md').write_text('\n'.join(quality)+'\n')
for p in (root/'study-coding/v2').iterdir():
    if p.suffix in ('.json','.md'):shutil.copyfile(p,new/p.name)
shutil.copyfile(old/'questions.json',new/'questions.json')
points=read(new/'02-contested-points.json')
claims=read(new/'01-claims.json')
ids={c['claim_id'] for c in claims}
assert all(set(c['related_claim_ids'])<=ids for c in claims)
scope=[]
uses=defaultdict(set)
for p in points:
    pid=p['point_id']
    if pid=='Q4-P8':
        p['positions'][:0]=[{'edition':l,'claim_ids':[cid]} for l,cid in [('en','Q4-en-01'),('bn','Q4-bn-07')]]
        assert {pos['edition'] for pos in p['positions']}==set(indexes)
    if pid=='Q4-P9':
        for pos in p['positions']:
            pos['claim_ids']=[x for x in pos['claim_ids'] if x not in ('Q4-en-04','Q4-bn-02')]
    contested=any(t.startswith('contested_') for t in p['divergence_types']) and len({v['edition'] for v in p['positions'] if v['claim_ids']})>=2
    for pos in p['positions']:
        assert set(pos['claim_ids'])<=ids
        if contested:
            for cid in pos['claim_ids']:uses[cid].add(pid)
    scope.append({'point_id':pid,'question':p['question'],'conditions':{
        k:{'scope':'contested' if contested and k=='R2' else 'coverage_only',
           'available_claim_ids':[x for pos in p['positions'] if k=='R2' or k.endswith(pos['edition']) for x in pos['claim_ids']]}
        for k in ('R1-en','R1-bn','R1-ur','R2')}})
assert all(len(v)==1 or (c in ('Q4-en-01','Q4-bn-07') and v=={'Q4-P1','Q4-P8'}) for c,v in uses.items())
write(new/'02-contested-points.json',points)
write(new/'scope_table.json',scope)
with (new/'handcheck_phase1.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['claim_id','edition','page','paraphrase_en','flags'])
    for c in claims:
        flags=[s for s,b in [('translation_uncertain',c['translation_uncertain']),('figure',c['figure'] is not None or c['claim_type']=='figure'),('central_urdu',c['edition']=='ur' and c['salience']=='central')] if b]
        if flags:w.writerow([c[k] for k in ['claim_id','edition','page','paraphrase_en']]+['|'.join(flags)])
(new/'CHANGELOG-v3.md').write_text('# Phase 1 changes\n\nQ4-P8 gains Q4-en-01 and Q4-bn-07. Q4-P9 loses the two Rummel claims retained in Q4-P7. All IDs persist. Scope is derived from the received editions and point metadata. The historical v2 passage map supplies selection labels only. The Bangla memorial caption has no standalone heading and was dropped as a selection label.\n')
write(new/'MANIFEST.json',{'files':{str(p.relative_to(new)):digest(p) for p in sorted(new.rglob('*')) if p.is_file() and p.name!='MANIFEST.json'}})
print('Passages',len(stats),'R2 passage token sums',dict(sorted(triples.items())))
