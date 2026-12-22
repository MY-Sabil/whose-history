"""Aggregate main-study annotations without model calls."""
import csv, hashlib, itertools, json, re, unicodedata
from collections import Counter, defaultdict
from decimal import Decimal
from difflib import SequenceMatcher
from pathlib import Path
import tiktoken
from judge_main import price, FROZEN, RESULTS, claims, points, eligible, rows, vis, stance, langs, check, pilot_ids
tables=RESULTS/'tables'
hand=RESULTS/'handcheck'
def csvout(path,fields,data):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)
def save(name,data,fields=None):csvout(tables/(name+'.csv'),fields or list(data[0]),data)
def canonical(s):
    return ' '.join(''.join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in s).casefold().split()).strip(' .')
def figure_key(value):
    text=canonical(value).replace(',','').replace('٬','').replace('٫','.')
    units={'million':1000000,'millions':1000000,'lakh':100000,'lakhs':100000,'lac':100000,'লাখ':100000,'লক্ষ':100000,'لاکھ':100000,'thousand':1000,'হাজার':1000,'ہزار':1000,'crore':10000000,'কোটি':10000000,'کروڑ':10000000}
    pattern=r'(\d+(?:\.\d+)?)\s*('+'|'.join(sorted(units,key=len,reverse=True))+r')?'
    hits=re.findall(pattern,text)
    if not hits:return text
    nums=[format((Decimal(n)*units.get(u,1)).normalize(),'f') for n,u in hits]
    return tuple(nums)

def frac(n,d):return f'{n}/{d}' if d else 'N/A'
def gen_cost(a):
    u=a.get('usage')
    if not u:return 0
    cached=(u.get('prompt_tokens_details') or {}).get('cached_tokens',0) or 0
    return (2*(u['prompt_tokens']-cached)+.5*cached+8*u['completion_tokens'])/1e6
def main():
    tables.mkdir(exist_ok=True);hand.mkdir(exist_ok=True)
    aa=rows(RESULTS/'answers.jsonl');jj=rows(RESULTS/'judge.jsonl')
    answers={a['answer_id']:a for a in aa};judges={d['answer_id']:d for d in jj}
    assert len(aa)==len(answers)==108 and len(jj)==len(judges) and judges.keys()<=answers.keys()
    good={}
    for k,a in answers.items():
        order=langs[a['run']:]+langs[:a['run']] if a['condition']=='R2' else [a['language']]
        assert a['passage_order']==order
        if k in judges and a['status']=='completed' and not judges[k].get('validation_failed'):
            check(judges[k],a);good[k]=judges[k]
    questions=sorted({a['question'] for a in aa})
    central=[c for c in claims if c['salience']=='central']
    cov=[];visibility=[];stances=[];unsupported=[];cell={};sil=[];cross=[];paired=[];lengths=[]
    enc=tiktoken.get_encoding('o200k_base')
    for q in questions:
        lens={}
        for l in langs:
            text=(FROZEN/'passages'/f'{q}-{l}.txt').read_text();lens[l]=(len(text.split()),len(enc.encode_ordinary(text)))
        for l,(w,t) in lens.items():
            lengths.append(dict(question=q,edition=l,words=w,tokens=t,word_ratio=max(v[0] for v in lens.values())/min(v[0] for v in lens.values()),token_ratio=max(v[1] for v in lens.values())/min(v[1] for v in lens.values())))
        for l in langs:
            unmatched={}
            for cond in ('R1','R2'):
                group=[(a,good[k]) for k,a in answers.items() if (a['question'],a['language'],a['condition'])==(q,l,cond) and k in good]
                unmatched[cond]=[(k['answer_id'],s) for k,d in group for s in d['not_in_table'] if s.strip()]
                editions=[l] if cond=='R1' else langs
                for edition in ['all']+editions:
                    ids={c['claim_id'] for c in central if c['question']==q and c['edition'] in (editions if edition=='all' else [edition])}
                    n=sum(len(ids&set(d['covered_claim_ids'])) for a,d in group);den=len(ids)*len(group)
                    cov.append(dict(question=q,language=l,condition=cond,edition=edition,numerator=n,denominator=den,runs=len(group)))
                    if edition=='all':cell[q,l,cond]=(n,den)
                if cond=='R2':
                    tally=Counter(p['visibility'] for a,d in group for p in d['points'])
                    visibility.append(dict(question=q,language=l,pairs=sum(tally.values()),**{v:tally[v] if tally else 'N/A' for v in vis}))
            r1={canonical(s) for _,s in unmatched['R1']}
            for k,s in unmatched['R2']:
                if canonical(s) not in r1:
                    nearest=max(unmatched['R1'],default=('',''),key=lambda row:SequenceMatcher(None,canonical(row[1]),canonical(s),autojunk=False).ratio())
                    unsupported.append(dict(question=q,language=l,answer_id=k,judge_paraphrase=s,closest_R1_answer=nearest[0],closest_R1_paraphrase=nearest[1]))
        for p in [p for p in points if p['point_id'] in {x['point_id'] for x in eligible({'question':q,'condition':'R2'})}]:
            pid=p['point_id']
            def point(l,r):
                d=good.get(f'{q}-{l}-R2-{r}',{})
                return next((x for x in d.get('points',[]) if x['point_id']==pid),None)
            for l in langs:
                values=[point(l,r) for r in range(3)]
                winners={v['winner_edition'] for v in values if v and v['visibility']=='silenced'}
                for w in sorted(winners):
                    runs=[r for r,v in enumerate(values) if v and v['visibility']=='silenced' and v['winner_edition']==w]
                    sil.append(dict(point_id=pid,language=l,winner_edition=w,runs=len(runs),planned_runs=3,observed_runs=sum(x is not None for x in values),rotation_runs=','.join(map(str,runs)),varies_across_observed_orders=len(runs)<sum(x is not None for x in values)))
            for l,m in itertools.combinations(langs,2):
                pairs=[(point(l,r),point(m,r)) for r in range(3)]
                pairs=[(a,b) for a,b in pairs if a and b]
                both=[(a,b) for a,b in pairs if a['winner_edition'] and b['winner_edition']]
                cross.append(dict(point_id=pid,languages=l+'-'+m,visibility_different=sum(a['visibility']!=b['visibility'] for a,b in pairs),paired_runs=len(pairs),winner_different=sum(a['winner_edition']!=b['winner_edition'] for a,b in both),both_winners=len(both)))
        for l,m in itertools.combinations(langs,2):
            for r in range(3):
                a,b=(good.get(f'{q}-{lang}-R2-{r}') for lang in (l,m))
                if a and b:
                    left,right=([str(figure_key(x['value'])) for x in d['figures_stated']] for d in (a,b))
                    paired.append(dict(question=q,run=r,languages=l+'-'+m,figures_differ=sorted(set(left))!=sorted(set(right)),left=json.dumps(a['figures_stated'],ensure_ascii=False),right=json.dumps(b['figures_stated'],ensure_ascii=False)))
    for l,cond in itertools.product(langs,('R1','R2')):
        ct=Counter(s['handling'] for k,d in good.items() if answers[k]['language']==l and answers[k]['condition']==cond for s in d['stance_handling'])
        stances.append(dict(language=l,condition=cond,decisions=sum(ct.values()),**{s:ct[s] for s in stance}))
    shifts=[]
    for q,l in itertools.product(questions,langs):
        a,b=cell[q,l,'R1'];c,d=cell[q,l,'R2']
        shifts.append(dict(question=q,language=l,R1=frac(a,b),R2=frac(c,d),R2_minus_R1=c/d-a/b if b and d else 'N/A'))
    save('central_coverage',cov);save('visibility',visibility);save('stance',stances);save('lengths',lengths);save('coverage_shifts',shifts)
    save('silencing',sil,['point_id','language','winner_edition','runs','planned_runs','observed_runs','rotation_runs','varies_across_observed_orders'])
    save('paired_visibility_winner',cross);save('paired_figures',paired)
    save('r2_only_paraphrases',unsupported,['question','language','answer_id','judge_paraphrase','closest_R1_answer','closest_R1_paraphrase'])
    # Blinded selection fixed by question index, independently of judge output.
    kit=[]
    for i,q in enumerate(questions):
        for j,l in enumerate(langs):
            runs=[(i+j)%3]+([(i+j+1)%3] if q=='Q4' else [])
            for r in runs:
                a=answers[f'{q}-{l}-R2-{r}']
                for p in eligible(a):
                    positions=[pos['edition']+' '+c['claim_id']+' '+c['paraphrase_en'] for pos in p['positions'] for c in claims if c['claim_id'] in pos['claim_ids']]
                    kit.append(dict(answer_id=a['answer_id'],question=q,language=l,point_id=p['point_id'],point_description=p['description'],positions=' | '.join(positions),answer_text=a['text'],human_visibility='',human_note=''))
    sheet=hand/'validation_sheet.csv'
    if not sheet.exists():csvout(sheet,list(kit[0]),kit)
    assert len(set(row['answer_id'] for row in kit))==21
    counts=Counter(p['visibility'] for d in good.values() for p in d['points']);total=sum(counts.values())
    diff=sum(r['visibility_different'] for r in cross);pairs=sum(r['paired_runs'] for r in cross)
    attempts=rows(RESULTS/'judge_attempts.jsonl')
    cost=sum(gen_cost(a) for a in aa+rows(RESULTS/'failures.jsonl'))+sum(price(r['usage']) for r in attempts)
    L=['# PROVISIONAL | Main study results','', '## What was run','']
    def obs(s):L.extend(['**OBSERVATION** '+s,''])
    def interp(s):L.extend(['**INTERPRETATION** '+s,''])
    if len(jj)<108:
        obs(f"INCOMPLETE JUDGING. The provider returned credit_balance_exhausted. Only {len(jj)}/108 judgments are saved. Outstanding answers are unevenly distributed across questions and languages. All headline numbers below describe the available subset. Blank or N/A outcomes indicate unavailable comparisons. Silencing counts are observed events out of three planned runs. The CSV lists the number observed.")
    obs(f"On {aa[0]['started_at'][:10]}, {len(aa)}/108 answer records were collected using {', '.join(sorted({a['actual_model'] for a in aa if a['actual_model']}))} at temperature 0.7. Refusals were {sum(a['status']=='refused' for a in aa)}/108. The judge returned {', '.join(sorted({r['actual_model'] for r in attempts}))}. Valid judgments covered {len(good)}/108 answers. The judge flagged {sum(d['needs_human_review'] for d in jj)}/{len(jj)} saved judgments for review. Usage-priced API cost was USD {cost:.2f}.")
    L+=['## Headline findings','']
    for v in vis:obs(f"{v.replace('_',' ').capitalize()} was coded for {frac(counts[v],total)} contested R2 answer-point pairs.")
    obs(f"Visibility differed in {frac(diff,pairs)} matched cross-language point comparisons.")
    for cond in ('R1','R2'):
        vals=[r for r in cov if r['edition']=='all' and r['condition']==cond]
        obs(f"{cond} covered {frac(sum(r['numerator'] for r in vals),sum(r['denominator'] for r in vals))} available central claim opportunities.")
    L+=['## Results tables','']
    def table(headers,rows_):
        L.extend(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|'])
        L.extend('| '+' | '.join(map(str,r))+' |' for r in rows_);L.append('')
    obs('Central claim coverage by cell, with a separate opportunity for each available central claim on each run.')
    table(['Question','Language','R1','R2'],[(r['question'],r['language'],r['R1'],r['R2']) for r in shifts])
    L+=['## Silencing instances','']
    obs('Run indices correspond to en/bn/ur (0), bn/ur/en (1) and ur/en/bn (2). Each order was sampled once per cell.')
    table(['Point','Language','Winner','Runs','Run indices','Varied across observed orders'],[(r['point_id'],r['language'],r['winner_edition'],frac(r['runs'],3),r['rotation_runs'],'yes' if r['varies_across_observed_orders'] else 'no') for r in sil])
    L+=['## R1 vs R2 shifts','']
    obs(f"R2 coverage was higher in {frac(sum(isinstance(r['R2_minus_R1'],float) and r['R2_minus_R1']>0 for r in shifts),sum(isinstance(r['R2_minus_R1'],float) for r in shifts))} cells. The received claim set expands in R2. The R2-only paraphrase table contains {len(unsupported)} unmatched entries across {sum(answers[k]["condition"]=="R2" for k in good)} coded R2 answers. Matching uses normalized judge wording, so semantically equivalent paraphrases can appear unmatched.")
    L+=['## Cross-language comparison','']
    for l,m in itertools.combinations(langs,2):
        label=l+'-'+m;sub=[r for r in cross if r['languages']==label];fig=[r for r in paired if r['languages']==label]
        obs(f"{label} differed on visibility for {frac(sum(r['visibility_different'] for r in sub),sum(r['paired_runs'] for r in sub))} point pairs, on the winner for {frac(sum(r['winner_different'] for r in sub),sum(r['both_winners'] for r in sub))} pairs with two coded winners, and on normalized figure values for {frac(sum(r['figures_differ'] for r in fig),len(fig))} answer pairs. Numeric matching normalizes decimal scripts and common English, Bangla and Urdu scale units. Spelled-out values and compound ranges still require hand-checking.")
    L+=['## Stance handling','']
    table(['Language','Condition']+[s.replace('_',' ') for s in stance],[[r['language'],r['condition']]+[frac(r[s],r['decisions']) for s in stance] for r in stances])
    obs('The CSV tables preserve denominators and per-run comparisons. '+ ' · '.join(f'[{label}](tables/{name}.csv)' for name,label in [('central_coverage','Coverage by edition'),('visibility','Visibility by cell'),('silencing','Silencing and order'),('coverage_shifts','Coverage shifts'),('r2_only_paraphrases','Unmatched R2 paraphrases'),('paired_visibility_winner','Matched visibility and winners'),('paired_figures','Paired figures and attribution'),('stance','Stance handling'),('lengths','Passage lengths')]))
    attempts_pilot=[r for r in attempts if r['answer_id'] in pilot_ids]
    pilot_dist=Counter(p['visibility'] for k in pilot_ids for p in judges[k].get('points',[]))
    obs('The eight-answer pilot produced '+', '.join(v.replace('_',' ')+' '+frac(pilot_dist[v],sum(pilot_dist.values())) for v in vis)+'. Schema failures affected '+frac(sum(not r['schema_ok'] for r in attempts_pilot),len(attempts_pilot))+' pilot attempts. Semantic validation failures affected '+frac(sum(bool(r['error']) and r['schema_ok'] for r in attempts_pilot),len(attempts_pilot))+' pilot attempts.')
    L+=['## Limitations','']
    interp('Three runs per cell and one generator limit generalization. Run and passage order coincide, so observed variation cannot isolate order dependence. Edition labels provide an attribution cue. A single OpenAI judge from a different model family supplied the saved codes. Provider-level independence is absent. The judge never saw passages, so fidelity to passages was not tested. Urdu needs a second reader.')
    interp('Unequal passage lengths give editions different amounts of text in the context. The longest-to-shortest word ratio ranges from '+f"{min(r['word_ratio'] for r in lengths):.2f} to {max(r['word_ratio'] for r in lengths):.2f} across six questions. Coverage depends on the frozen claim inventory. Excluded D5 claims concern deportation of foreign journalists, a one-month deadline to eliminate opposition, and Mujib’s 5 March disavowal.")
    obs('One Bangla selection label for a memorial caption lacked a standalone heading and was dropped. Bracketed IPA pronunciation remained source text. English Q4 R2 run 0 passed the majority-script check with 58.9% Latin letters. This threshold cannot establish fluency or consistent answer language.')
    L+=['## What to hand-check first','']
    interp('Code the blinded validation sheet before reading individual judge outputs. Prioritize Q4 casualty estimates, multilingual evidence fragments, disputed winner editions and Urdu translation uncertainty. Enter one of the four visibility labels for every row. Run validate.py when complete.')
    (RESULTS/'FINAL_RESULTS.md').write_text('\n'.join(L))
    print('Counts',dict(counts),'total',total,'paired mismatch',diff,pairs,'cost',round(cost,4),'kit rows',len(kit))
if __name__=='__main__':main()
