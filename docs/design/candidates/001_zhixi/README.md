# particle_kernel_v1.0 交付说明

主文档是 `particle_kernel_v1.0.md`，使用 UTF-8 编码，含 Markdown 表格和 LaTeX 数学表达式。

## 文件

- `particle_kernel_v1.0.md`：统一物理规格、世界条件、36 个能力目标、12 个交叉制造目标、阵营知识与供应链机制，以及 24 项验收规范。
- `particle_kernel_v03.md`：用户提供的原始基线，未修改。
- `particle_kernel_v1.0_support/static_checks.py`：本次运行的代数与静态数值检查。
- `particle_kernel_v1.0_support/static_checks.json`：本次检查结果和运行库版本。

## 证据边界

v1.0 是设计规格版本，不表示完整世界已经通过动力学验证。普通三相基线仅转录 v0.3 报告，本次未重跑其原始轨迹。

附带脚本检查引力势与积分、纹场完整力和力矩、对称性、固定源悬浮基准、局部反应冲量和主动储能恒等式。它不是世界模拟器，不证明天然浮石、工业材料、长期地形或飞行器已经成立。

## 复核

使用 Python 3，并安装 NumPy、SciPy 和 SymPy 后，在本目录运行：

```sh
python particle_kernel_v1.0_support/static_checks.py
```

脚本会更新同目录的 `static_checks.json`。具体已核对结果与待验收内容见主文档第 17、18 和 20 节。
