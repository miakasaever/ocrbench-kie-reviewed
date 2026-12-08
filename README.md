# OCRBench KIE Reviewed

Human-reviewed OCRBench v2 KIE annotations and an accompanying evaluator. Unofficial.

在使用 OCRBench v2 KIE 评估模型时，我们发现，部分错误得分来自参考标注或评分方式，而不完全是模型识别、提取能力的问题。因此，我们结合原图进行了人工复核，同时修订 annotation 和评估程序，希望尽可能减少这些因素对模型能力评估的影响。

本仓库提供修订后的标注、独立评分程序和修改记录，方便后续研究者复用与检查。这是非官方版本，目前的人工复核围绕已发现的疑点展开，尚未覆盖所有题目。

## 发现了哪些问题

人工复核中主要发现了以下几类问题：

- **参考答案与原图不一致**：包括数字、小数点、单位和符号的错误。
- **题目与答案要求不一致**：题目要求提取的信息与参考答案对应的内容不同，或未说明单位、表达形式等要求。
- **格式差异被当作内容错误**：空白占位符、转义字符以及同一数值的不同表达方式，可能使正确提取的答案失分。
- **重复或难以辨认的样本**：同图同题重复出现，或图中文字连人工也无法可靠确认。

对于这些问题，我们根据人工复核结果修订题目和答案，对无法可靠判断的样本予以排除，并合并重复题。逐项记录保留在 [标注说明](docs/ANNOTATIONS.md) 和 [changes.json](kie_reviewed/data/changes.json) 中。

## 评分程序做了哪些调整

修正参考答案之外，我们也调整了评分程序，使它与人工复核后的标注口径一致：

- 按字段核对答案，统一处理普通空格和大小写差异。
- 对已确认的字段，接受含义相同的单位、金额等表达；明确空白位置的占位符处理方式。
- 保留影响含义的数字和符号，不通过普遍删除符号或宽泛的子串匹配提高分数。
- 将缺失字段、额外字段和未返回答案纳入计分，避免只统计成功样本。
- 核对预测对应的问题版本，防止题目修改后继续沿用旧问题的回答。

这些调整用于减少标注和表达差异造成的误判。**人工复核同时作用于 annotation 和评估程序，是为了让得分尽可能准确地反映模型能力。** 具体规则见 [评分说明](docs/SCORING.md)。

程序分别报告各题得分的平均值（macro）、全部字段的正确比例（micro）、整题完全正确比例（exact），以及未提交预测的题数（missing）。本版本与官方评估口径有所不同，使用时应注明数据和评分版本；修订后的分数变化不代表模型本身得到改进。

## 数据与版本

当前版本为 `0.1.0`，评分协议为 `kie-reviewed-2`。

发布数据包含 **794 道 OCRBench v2 KIE 题目，中文 399 道、英文 395 道**，并附有来源索引、图片哈希、修订和排除记录。原始数据保持不变，本仓库不分发图片。v1 标注暂未纳入，原因见 [NOTICE.md](NOTICE.md)。

## 使用方法

评分只需要 Python 3.10 或更新版本，无需 GPU 或模型服务。在仓库根目录运行：

```bash
# 检查数据与运行测试
python -m kie_reviewed validate
python -m unittest discover -s tests -v

# 导出模型输入，不包含参考答案
python -m kie_reviewed export-inputs --output inputs.jsonl
```

请将导出的输入用于模型推理，不要把包含答案的 `kie_reviewed/data/reviewed-v2.jsonl` 传给模型。预测文件采用 JSONL 格式，每行包含以下三个字段：

```json
{"id":"v2-00500","question_sha256":"对应输入记录中的问题哈希","answer":{"字段名":"提取值"}}
```

未知字段值使用 `null`，确认空白使用 `""`；整次请求失败可记录为 `answer:null`。`question_sha256` 应对应实际提交给模型的问题；题意发生修改后需要重新推理。

```bash
python -m kie_reviewed score \
  --predictions predictions.jsonl \
  --output scores.json
```

默认对全部 794 题计分，未提交预测的题仍计入分母。子集评估可通过 `--dataset subset.jsonl` 指定，并在报告中说明选样方法和题数。输出文件需使用新路径，程序不会覆盖已有文件。

仓库提供了一组用于熟悉接口的合成样例：

```bash
python -m kie_reviewed score \
  --dataset examples/dataset.jsonl \
  --predictions examples/predictions.jsonl \
  --output example-scores.json
```

也可以通过 `python -m pip install .` 安装，随后使用 `kie-reviewed` 命令。

## 获取图片

请从 [OCRBench v2 数据集](https://huggingface.co/datasets/ling99/OCRBench_v2) 获取以下版本的三个 Parquet 分片：

```text
revision: c7e7cdf23bdb6774661e9b0caf0d9935a42feb8b
data/test-00000-of-00003.parquet
data/test-00001-of-00003.parquet
data/test-00002-of-00003.parquet
```

将分片放在同一目录后，可用下列命令提取对应图片。此功能需要可选依赖 PyArrow，评分本身不需要。

```bash
python -m pip install '.[images]'
python -m kie_reviewed export-images \
  --parquet-dir upstream/data --output images
```

工具会核对来源记录和图片哈希，保存原始图像字节。输出目录必须尚不存在；若核验失败，请检查下载的数据版本。导出的模型输入通过 `images/<sha>.jpg` 定位图片。

## 反馈与来源

欢迎提交新的标注疑点，并附上样本 ID、原图依据和修改建议，格式见 [CONTRIBUTING.md](CONTRIBUTING.md)。已有运行检查见 [VALIDATION.md](docs/VALIDATION.md)。

本项目基于 [OCRBench / MultimodalOCR](https://github.com/Yuliang-Liu/MultimodalOCR) 和 [OCRBench v2 数据集](https://huggingface.co/datasets/ling99/OCRBench_v2)。使用时请引用上游工作，并注明采用本仓库的修订版本和评分口径。

新增代码采用 MIT 许可，保留上游版权声明。数据来源与分发范围见 [NOTICE.md](NOTICE.md)，许可见 [LICENSE](LICENSE)。
