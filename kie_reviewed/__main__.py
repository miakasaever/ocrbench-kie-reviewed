import argparse,json
from pathlib import Path
from .io import load_dataset,load_jsonl,write_new,DEFAULT_DATASET
from .scoring import score_records

def main():
    parser=argparse.ArgumentParser(description='Human-reviewed KIE annotations and deterministic scoring')
    subs=parser.add_subparsers(dest='command',required=True)
    score=subs.add_parser('score');score.add_argument('--dataset',type=Path,default=DEFAULT_DATASET);score.add_argument('--predictions',type=Path,required=True);score.add_argument('--output',type=Path,required=True)
    export=subs.add_parser('export-inputs');export.add_argument('--dataset',type=Path,default=DEFAULT_DATASET);export.add_argument('--output',type=Path,required=True)
    validate=subs.add_parser('validate');validate.add_argument('--dataset',type=Path,default=DEFAULT_DATASET)
    images=subs.add_parser('export-images');images.add_argument('--dataset',type=Path,default=DEFAULT_DATASET);images.add_argument('--parquet-dir',type=Path,required=True);images.add_argument('--output',type=Path,required=True)
    a=parser.parse_args();rows=load_dataset(a.dataset)
    if a.command=='score':
        result=score_records(rows,load_jsonl(a.predictions));write_new(a.output,result);print(json.dumps(result['groups'],ensure_ascii=False,indent=2))
    elif a.command=='export-inputs':
        with a.output.open('x',encoding='utf-8') as f:
            for r in rows:
                safe={k:r[k] for k in ['id','cohort','question','question_sha256']}
                safe['output_keys']=list(r['fields'])
                for k in ['image','image_sha256','source']:
                    if k in r:safe[k]=r[k]
                f.write(json.dumps(safe,ensure_ascii=False)+'\n')
    elif a.command=='export-images':
        from .images import export_images
        print(json.dumps(export_images(rows,a.parquet_dir,a.output),indent=2))
    else:print(json.dumps({'valid':True,'questions':len(rows)},indent=2))
if __name__=='__main__':main()
