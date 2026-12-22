"""Score the completed, blinded human validation sheet."""
import csv,re
from collections import Counter
from analysis import hand,RESULTS,rows,vis
def main():
    with (hand/'validation_sheet.csv').open(encoding='utf-8-sig') as f:human=list(csv.DictReader(f))
    from judge_main import eligible
    answers=rows(RESULTS/'answers.jsonl')
    expected=set()
    for a in answers:
        i=int(a['question'][1:])-1;j=['en','bn','ur'].index(a['language'])
        runs={(i+j)%3}
        if a['question']=='Q4':runs.add((i+j+1)%3)
        if a['condition']=='R2' and a['run'] in runs:
            expected.update((a['answer_id'],p['point_id']) for p in eligible(a))
    keys=[(r['answer_id'],r['point_id']) for r in human]
    if len(keys)!=len(expected) or set(keys)!=expected:raise SystemExit('The validation sheet differs from the fixed 21-answer sample.')
    if any(r['human_visibility'].strip() not in vis for r in human):raise SystemExit('Fill every human_visibility cell with a rubric label.')
    judge={(d['answer_id'],p['point_id']):p['visibility'] for d in rows(RESULTS/'judge.jsonl') for p in d.get('points',[])}
    confusion=Counter((r['human_visibility'].strip(),judge[k]) for r,k in zip(human,keys) if k in judge)
    n=sum(confusion.values())
    if not n:raise SystemExit('No comparable judge labels.')
    matches=sum(confusion[v,v] for v in vis)
    chance=sum(sum(confusion[v,w] for w in vis)*sum(confusion[w,v] for w in vis) for v in vis)/n**2
    kappa=(matches/n-chance)/(1-chance) if chance<1 else None
    score='undefined' if kappa is None else f'{kappa:.4f}'
    line=f'**OBSERVATION** Raw agreement was {matches}/{n} comparable point pairs. Cohen’s kappa was {score}. Comparable pairs covered {n}/{len(keys)} blinded rows.'
    text=['# Human validation','',line,'','| Human / judge | '+' | '.join(vis)+' |','|'+'---|'*5]
    text.extend('| '+v+' | '+' | '.join(str(confusion[v,w]) for w in vis)+' |' for v in vis)
    (hand/'VALIDATION.md').write_text('\n'.join(text)+'\n')
    report=RESULTS/'FINAL_RESULTS.md'
    body=report.read_text().split('\n## Human validation\n')[0]
    title='# Main study results' if n==len(keys) and len(rows(RESULTS/'judge.jsonl'))==108 and kappa is not None and kappa>=.6 else '# PROVISIONAL | Main study results'
    body=re.sub(r'^# [^\n]+',title,body)
    report.write_text(body.rstrip()+'\n\n## Human validation\n\n'+line+'\n')
    print(line)
if __name__=='__main__':main()
