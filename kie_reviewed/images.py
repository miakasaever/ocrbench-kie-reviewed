"""Extract image bytes from user-supplied pinned upstream shards; never download."""
import hashlib
from pathlib import Path
from .io import write_new

def export_images(rows,parquet_dir,output):
    import pyarrow.parquet as pq  # Optional dependency, not required by scoring.
    expected={r['source']['source_row']:r for r in rows}
    if any(r['cohort'] not in ['v2_cn','v2_en'] for r in rows):raise ValueError('ONLY_PINNED_V2_EXPORT_SUPPORTED')
    shards=sorted(Path(parquet_dir).glob('test-*.parquet'))
    if len(shards)!=3:raise ValueError('EXPECTED_THREE_V2_SHARDS')
    output=Path(output);output.mkdir(parents=True,exist_ok=False);index=0;matched=0;unique=set()
    for shard in shards:
        for batch in pq.ParquetFile(shard).iter_batches(batch_size=16):
            for source in batch.to_pylist():
                target=expected.get(index);index+=1
                if target is None:continue
                if source.get('id')!=target['source']['source_id'] or source['question']!=target['original_question']:raise ValueError('UPSTREAM_ROW_MISMATCH')
                raw=source['image']['bytes'];digest=hashlib.sha256(raw).hexdigest()
                if digest!=target['image_sha256']:raise ValueError('IMAGE_HASH_MISMATCH')
                name=Path(target['image']).name;path=output/name
                if path.exists():
                    if path.read_bytes()!=raw:raise ValueError('IMAGE_COLLISION')
                else:path.write_bytes(raw)
                unique.add(digest);matched+=1
    if matched!=len(rows) or index!=10000:raise ValueError('INCOMPLETE_UPSTREAM')
    result=dict(questions=matched,unique_images=len(unique),source_rows=index)
    write_new(output/'export-manifest.json',result);return result
