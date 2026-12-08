# Attribution and redistribution scope

This is an independent derivative, not an official OCRBench release and not endorsed by its authors.

- OCRBench / OCRBench v2 code: https://github.com/Yuliang-Liu/MultimodalOCR
- Inspected upstream code revision: `5770b5c93855027207b3d6511f11d108853a18c3`.
- OCRBench v2 annotations: https://huggingface.co/datasets/ling99/OCRBench_v2
- Dataset revision used: `c7e7cdf23bdb6774661e9b0caf0d9935a42feb8b`.
- The v2 dataset card declares MIT. The upstream MIT notice is preserved in `licenses/OCRBench-MIT.txt` (Copyright 2023 Yuliang Liu).
- This release includes derivative v2 textual annotations, source row identifiers/image hashes, changes and exclusion records. Source images and original Parquet files are NOT included. Users obtain the pinned data from its upstream distributor and remain responsible for source-specific conditions.
- v1 was part of local evaluation, but its HF dataset card did not state the same explicit license. Its unchanged full annotations are NOT redistributed here. The scorer accepts a user-prepared dataset with the documented contract, including single-field v1-style questions.

New code and authored documentation are under the root MIT license. MIT does not claim ownership of upstream documents, images, trademarks, or personal information. No server paths, credentials, model checkpoints or API responses are included.

Known provenance limits: this derivative follows the HF distribution; it has not been byte-compared against the separate Google Drive release. Targeted user review is not an independent reannotation of all samples. Please cite the upstream benchmark when using its samples, and separately identify this derivative version and scoring policy.
