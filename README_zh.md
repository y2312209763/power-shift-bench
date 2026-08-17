# PowerShiftBench

**一个用于量化评测电力巡检视觉模型在多维数据分布偏移下鲁棒性的可控基准工具。**

[English](README.md) · [方法说明](docs/methodology.md) · [发布检查清单](docs/release-checklist.md)

PowerShiftBench 对同一批评测图片生成成对的、可控的偏移版本。这样，不同场景下的性能变化主要可归因于受控的数据偏移，而不是图片本身难度不同。绝缘子缺陷检测是示例任务，工具本身不绑定任何检测框架。

## 功能

- 七种具有物理解释性的偏移：Gamma、HSV、Gaussian Blur、Motion Blur、JPEG 压缩、噪声注入、半透明区域遮挡。
- 十种可复现预设场景：雾天、夜间、高速、传输、遮挡、极端等。
- 使用综合退化指数 CDI，同时表达偏移强度与覆盖范围。
- 从各场景模型指标计算性能衰减 `R`，拟合 `R = S × CDI + b`，以斜率 `S` 表示模型对偏移的敏感度。
- 接受任意检测模型导出的场景指标 CSV，生成 JSON 和 CSV 报告。

## 快速开始

```powershell
git clone https://github.com/<your-account>/power-shift-bench.git
cd power-shift-bench
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"

psbench list-scenes
psbench generate --input path/to/images --output artifacts/shifted --seed 42
psbench analyze --metrics examples/demo_metrics.csv --output reports/demo
```

`analyze` 输入 CSV 的格式为 `scene,metric`。例如，分别对每个增强场景运行 YOLO 验证后，把其 `mAP50` 汇总为 CSV 即可生成 CDI–R 分析报告。

## 指标

| 指标 | 含义 |
| --- | --- |
| CDI | 只由偏移配置决定的 `[0,100]` 退化先验，融合强度与覆盖度。 |
| `R` | 相对性能衰减：`(P_clean − P_shifted) / P_clean × 100%`。 |
| `S` | CDI–R 最小二乘回归斜率；正值越大，模型对数据偏移越敏感。 |

所有场景均作用于同一组原始图片，保证不同 CDI 条件下的样本集合一致。

## 发布边界

公开仓库不要包含电网巡检原始数据、标注、模型权重、内部报告、专利材料或任何未获授权的第三方代码。当前仓库仅提供独立的偏移与分析工具；在确认评测标签映射正确、日志实例数正常前，不发布实验数值结论。

许可证需要由仓库所有者在公开前确认；详见[发布检查清单](docs/release-checklist.md)。
