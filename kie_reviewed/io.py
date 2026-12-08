"""Strict local JSONL boundaries, no network or model dependencies."""
import json
from pathlib import Path
from .scoring import digest_question,VERSION
DEFAULT_DATASET=Path(__file__).parent/'data/reviewed-v2.jsonl'
def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError('DUPLICATE_JSON_KEY: '+k)
        out[k]=v
    return out

def load_jsonl(path):
    return [json.loads(line,object_pairs_hook=unique_pairs) for line in Path(path).read_text(encoding='utf-8').splitlines() if line.strip()]

def load_dataset(path=DEFAULT_DATASET):
    rows=load_jsonl(path);seen=set()
    if not rows:raise ValueError('EMPTY_DATASET')
    for r in rows:
        if not isinstance(r,dict) or r.get('protocol')!=VERSION:raise ValueError('DATASET_PROTOCOL')
        if not isinstance(r.get('id'),str) or not isinstance(r.get('cohort'),str):raise ValueError('DATASET_ID')
        if r['id'] in seen:raise ValueError('DUPLICATE_DATASET_ID')
        seen.add(r['id'])
        if not isinstance(r.get('question'),str) or r.get('question_sha256')!=digest_question(r['question']):raise ValueError('DATASET_QUESTION_HASH')
        fields=r.get('fields')
        if not isinstance(fields,dict) or not fields:raise ValueError('DATASET_FIELDS')
        for k,f in fields.items():
            if not isinstance(k,str) or not isinstance(f,dict):raise ValueError('FIELD_CONTRACT')
            values=f.get('accepted')
            if not isinstance(values,list) or not values or any(not isinstance(v,str) for v in values):raise ValueError('ACCEPTED_VALUES')
            rule=f.get('rule',{'kind':'literal'})
            if not isinstance(rule,dict) or rule.get('kind') not in ['literal','blank_marker','literal_backslash','energy_either_unit']:raise ValueError('UNKNOWN_RULE')
            if any(not isinstance(v,str) for v in rule.get('aliases',[])):raise ValueError('ALIASES')
            if rule['kind']=='energy_either_unit':
                from decimal import Decimal,InvalidOperation
                qs=rule.get('quantities')
                if not isinstance(qs,list) or not qs:raise ValueError('QUANTITIES')
                for q in qs:
                    try:good=isinstance(q['value'],str) and Decimal(q['value']).is_finite() and Decimal(q['value'])>=0 and q['unit'].lower() in ['kj','kcal']
                    except (KeyError,TypeError,AttributeError,InvalidOperation):good=False
                    if not good:raise ValueError('QUANTITY_VALUE_UNIT')
    return rows

def write_new(path,data):
    with Path(path).open('x',encoding='utf-8') as f:json.dump(data,f,ensure_ascii=False,indent=2)
