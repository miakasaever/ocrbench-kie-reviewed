"""kie-reviewed-2: explicit field equivalence, never model-based judging."""
import argparse,json,re,hashlib
from decimal import Decimal
from pathlib import Path
VERSION='kie-reviewed-2'
def digest_question(question):return hashlib.sha256(question.encode('utf-8')).hexdigest()
def normalize(value):
    return value.lower().strip().replace('\n',' ').replace(' ','')
def energy_match(value, quantities):
    # Entire string must be quantities and finite separators, never a substring.
    text=value.lower().strip();matches=list(re.finditer(r'(\d+(?:\.\d+)?)\s*(kcal|kj)?',text))
    if not 1<=len(matches)<=len(quantities):return False
    residue=re.sub(r'(\d+(?:\.\d+)?)\s*(kcal|kj)?','',text)
    if re.sub(r'[\s/;|(),]','',residue):return False
    used=set()
    for m in matches:
        number,unit=m.groups();candidates=[i for i,q in enumerate(quantities) if Decimal(number)==Decimal(q['value']) and (unit is None or unit==q['unit'].lower())]
        if len(candidates)!=1 or candidates[0] in used:return False
        used.add(candidates[0])
    return True

def match_value(value, field):
    if not isinstance(value,str):return False
    rule=field.get('rule',{'kind':'literal'});kind=rule['kind']
    if kind=='energy_either_unit':return energy_match(value,rule['quantities'])
    if kind=='blank_marker':return value.strip() in ('','#','###')
    if kind=='literal_backslash':value=re.sub(r'\\+',lambda _: '\\',value)
    options=field['accepted']+rule.get('aliases',[])
    return any(normalize(value)==normalize(v) for v in options)

def score_answer(answer, fields):
    # Unknown values remain denominator errors; extra keys count even when null.
    if answer is None:answer={}
    if not isinstance(answer,dict):raise ValueError('ANSWER_MUST_BE_OBJECT')
    if any(not isinstance(k,str) or (v is not None and not isinstance(v,str)) for k,v in answer.items()):raise ValueError('ANSWER_VALUE_TYPE')
    remapped={}
    for key,value in answer.items():
        target=key
        for expected,field in fields.items():
            if field.get('rule',{}).get('kind')=='literal_backslash' and re.sub(r'\\+',lambda _: '\\',key)==expected:target=expected
        if target in remapped:raise ValueError('FIELD_ALIAS_COLLISION')
        remapped[target]=value
    keys=set(remapped)|set(fields);judgments={k:(k in fields and k in remapped and match_value(remapped[k],fields[k])) for k in sorted(keys)}
    correct=sum(judgments.values());n=len(keys)
    return dict(score=correct/n if n else 0.,correct=correct,denominator=n,exact=bool(fields) and all(judgments.values()),fields=judgments,unknown=sum(remapped.get(k) is None for k in fields))

def score_records(dataset,predictions):
    by={r['id']:r for r in dataset};pred={}
    for p in predictions:
        if not isinstance(p,dict) or set(p)!={'id','question_sha256','answer'}:raise ValueError('PREDICTION_CONTRACT')
        if p['id'] in pred:raise ValueError('DUPLICATE_PREDICTION')
        if p['id'] not in by:raise ValueError('EXCLUDED_OR_UNKNOWN_SAMPLE')
        if p['question_sha256']!=by[p['id']]['question_sha256']:raise ValueError('STALE_QUESTION_REQUIRES_RERUN')
        pred[p['id']]=p
    rows=[]
    for uid,r in by.items():
        p=pred.get(uid);result=score_answer(None if p is None else p['answer'],r['fields']);rows.append(dict(id=uid,cohort=r['cohort'],missing_prediction=p is None,**result))
    summary={}
    for g in sorted({r['cohort'] for r in rows}):
        rs=[r for r in rows if r['cohort']==g];den=sum(r['denominator'] for r in rs)
        summary[g]=dict(n=len(rs),macro=sum(r['score'] for r in rs)/len(rs),micro=sum(r['correct'] for r in rs)/den if den else 0.,exact=sum(r['exact'] for r in rs)/len(rs),missing=sum(r['missing_prediction'] for r in rs))
    return dict(protocol=VERSION,groups=summary,rows=rows)
