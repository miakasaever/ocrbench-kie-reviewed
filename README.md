# OCRBench KIE Reviewed

Community-reviewed OCRBench v2 KIE annotations and a standalone evaluator, with documented corrections, exclusions, and field-level scoring policies. Unofficial.

**经过针对性人工复核的 OCRBench v2 KIE 标注，以及可独立运行的确定性评分器。**

在使用原项目OCRBench v2 KIE进行测试时，发现了部分标注错误以及答案和题目描述不一致的case。为了减少数据集本身错误对后续研究者评估结果的误判，作者人工检查并修订了新的annotaion。它是作者维护的独立派生版本，**不是官方 OCRBench 修订**。

当前发布：`0.1.0`；评分协议：`kie-reviewed-2`。

## 包含什么

- **794道 v2 KIE题**：中文399、英文395。
- 修订后的问题、字段答案、可接受表达、逐字段评分规则。
- 修改清单、排除原因、重复题对应关系、上游行号和图片SHA256。
- 独立评分CLI、输入导出、原图本地提取工具、测试与GitHub Actions。

不包含原图、模型、OCR服务、API请求/密钥或本地项目依赖。评分只需 **Python 3.10+标准库**，无需GPU和网络。

本地原实验另有200道v1，合计994题；这200道v1完整标注未在本仓库重发，原因见[许可与来源](NOTICE.md)。不要把本仓库794题误称完整OCRBench v2的10000题。

## 快速开始：无需安装依赖

进入仓库根目录：

```bash
python -m kie_reviewed validate
python -m unittest discover -s tests -v

# 完全合成的小例子，仅用于验证接口，不是模型成绩
python -m kie_reviewed score \
  --dataset examples/dataset.jsonl \
  --predictions examples/predictions.jsonl \
  --output example-scores.json
```

也可安装为命令：

```bash
python -m pip install .
kie-reviewed validate
```

运行评分不需要第三方库；安装过程需setuptools。所有输出拒绝覆盖现有文件，请选新输出路径。

## 获取模型输入

```bash
python -m kie_reviewed export-inputs --output inputs.jsonl
```

导出的文件只有题目、输出键、源图定位、问题哈希等，不含答案。**不要把 `kie_reviewed/data/reviewed-v2.jsonl` 直接传入模型**，它是评分参考。

预测JSONL每行必须恰好包含：

```json
{"id":"v2-00500","question_sha256":"实际发送问题的SHA256","answer":{"字段":"提取值"}}
```

`question_sha256`从该次实际使用的inputs记录取得。字段未知使用`null`，明确空白使用`""`；整次失败可以`answer:null`。哈希不能靠事后换成新版本值来冒充重新推理。

```bash
python -m kie_reviewed score \
  --predictions predictions.jsonl \
  --output reviewed-scores.json
```

默认使用794题。未提交预测的题仍计入分母并得0分；排除ID、未知ID、重复ID、旧问题哈希报错。做明确子集实验时用`--dataset subset.jsonl`，并报告子集规则与分母，不能只提交成功预测后让程序缩小评测集。

## 图片如何取得

原图由用户从[上游v2数据集](https://huggingface.co/datasets/ling99/OCRBench_v2)自行获取。请固定revision：

```text
c7e7cdf23bdb6774661e9b0caf0d9935a42feb8b
```

下载其中`data/test-00000-of-00003.parquet`至`test-00002-of-00003.parquet`，放入同一目录。可使用HF网页或自己惯用的下载工具；本项目不在导入/评分时自动联网。

图片提取是可选功能，需要PyArrow：

```bash
python -m pip install '.[images]'
python -m kie_reviewed export-images \
  --parquet-dir upstream/data --output images
```

工具核对源行、原问题和每张图的SHA256，写入原始图片字节，不重编码。`images`目录必须不存在；失败时保留已有部分供诊断，不写成功清单。SHA核验失败应检查上游版本，不能关闭检查强行继续。图像路径相对于你导出的inputs所在工作目录解释，例如`images/<sha>.jpg`。

## 具体改了什么

详见[14项反馈与修订](docs/ANNOTATIONS.md)及机器可读的[changes.json](kie_reviewed/data/changes.json)。重点包括：

- `v2-00934`：问题原来问每日摄入百分比，参考却是食品含量；改成提取每100g含量，更换字段键，**必须重新推理**。
- `v2-01021/01102`：脂肪`22g→2.2g`、份量`18g→16g`；重复题合并。
- 能量拼接如`597141`拆成`597kJ / 141kcal`；已确认字段接受任一种正确能量表示。
- 指定字段的`#`/`###`与空串统一；
- 排除肉眼无法可靠辨认的`v2-00657`，保留排除原因。
- 五组完全同图同题合并，统一接受的写法。
- 人民币和多余反斜杠处理限于经过复核的字段，不全局抹掉符号。

原800题减1题不可读、5题重复=794。其他尚未核验的疑点不会因为“像错标”而自动修改。没有删除上游原始数据。

## 怎样计分

完整定义见[SCORING.md](docs/SCORING.md)。核心是**逐字段精确匹配＋已明确批准的局部等价规则**，不是模型裁判，不使用宽泛子串命中。

同时报告：

|指标|分母／含义|
|---|---|
|macro|先算每题正确字段比例，再按题等权平均|
|micro|所有正确字段数／所有计分字段数|
|exact|全部字段正确且无额外字段的题数／总题数|
|missing|完全没有预测记录的题数|

计分字段为参考键与预测键的并集。错误、缺失、额外字段均计罚。`null`与空串不同。能量允许`597`或`141`，但不接受`597141`或`597kcal`；该规则仅用于已批准的字段。

这里的成绩**不是官方benchmark成绩**。去重、改题、改答案或改评分都会影响可比性。旧官方成绩需保留；重算旧预测应明确标为事后诊断。改题的样本不能直接复用旧预测。已用于开发的样本不能再声称是未见测试集。

## 目录

```text
kie_reviewed/              独立评分与CLI
  data/reviewed-v2.jsonl    794题评分参考
  data/changes.json        逐项修改
  data/excluded.json       排除与去重映射
  data/manifest.json       来源版本、数量及数据哈希
examples/                  合成接口样例
tests/                    单元与CLI测试
docs/                     标注和指标说明
licenses/                  上游许可声明
```

## 贡献与纠错

发现疑点请按照[CONTRIBUTING.md](CONTRIBUTING.md)提交样本ID、来源位置、问题/旧答案/建议答案及理由。请区分事实错标、不可读、问题歧义、表达等价和模型错误，不以某个模型是否得分决定参考。修改必须带测试和版本记录，不能覆盖历史报告。

## 来源与许可

上游：[MultimodalOCR/OCRBench](https://github.com/Yuliang-Liu/MultimodalOCR)、[OCRBench v2数据卡](https://huggingface.co/datasets/ling99/OCRBench_v2)。v2数据卡声明MIT；本仓库保留上游版权声明，新增代码采用MIT。详见[NOTICE.md](NOTICE.md)和[LICENSE](LICENSE)。图片不随本仓库分发。

发布尚未包含模型新成绩；示例的满分仅是人为构造的接口自检。请引用上游基准，并在论文中单独标明使用的本派生版本、分母与评分协议。

发布前已完成的运行检查见[VALIDATION.md](docs/VALIDATION.md)。
