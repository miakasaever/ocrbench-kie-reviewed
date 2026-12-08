# 发布前验证（2026-12-08）

- unittest：22项通过。
- pytest：22项通过；与unittest为同一套测试，不累计为44项。
- validate：794条参考通过结构及问题哈希检查；测试另核对manifest中的数据文件SHA256。
- wheel离线构建成功，在临时独立venv安装后，从仓库外执行CLI仍可加载794条内置参考。
- 使用固定上游3个Parquet分片实测图片导出：扫描10000行，匹配794题、789张唯一图片；所有匹配图片的原始字节SHA256通过。
- 图片提取使用现有PyArrow 22.0.0；评分与测试使用标准库，无模型调用。未安装PyArrow的环境不能执行可选图片提取功能。
- 发布文件检查未发现服务器绝对路径或凭据模式；图片、模型和Parquet不纳入仓库。
- GitHub Actions仅已配置，本地测试通过不表示远端CI已经执行。

这是代码与数据完整性验证，不是模型效果评估，也不表示全部794题已独立人工核验。

复核命令：

```bash
python -m unittest discover -s tests -v
python -m kie_reviewed validate
python -m kie_reviewed score --dataset examples/dataset.jsonl --predictions examples/predictions.jsonl --output example-scores.json
```
