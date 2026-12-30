# 织隙 particle_kernel_v1.1 发布说明

日期：2026-12-30

## 本次交付

主文件是 `particle_kernel_v1.1.md`。它是基于本次上传 v1.0 全文的整合版，不只是独立的讨论附件。

原有材料、有限程引力、纹场、化学、地潮、六个研究入口、36 个分支能力与 12 个交叉目标保留。受几何影响的真值层、距离、方向、运动学、反应、能源与守恒条款已经作接口修订；新增第 21–27 节，集中收录动态空间几何、移动压缩构型、虫洞、拓扑事件、独立玩法与验收边界。

原始上传不覆盖。包内同时保留原上传字节、去除外层粘贴包装后的 v1.0 正文，以及可精确应用到该正文的差异补丁。本次生成的是会话交付文件，不代表已向任何远程仓库提交或合并。

## 阅读路线

| 目的 | 建议阅读位置 |
|---|---|
| 查看版本决策 | §1、§19.6–19.7 |
| 查看已经采纳的几何定义 | §21、§22.1–22.4 |
| 查看能量、转子和事件尚缺什么 | §22.5–22.7、§27 |
| 查看移动泡与速度结论 | §23 |
| 查看虫洞反例和跨口作用 | §24 |
| 查看超出传送门的独立玩法 | §25 |
| 查看验收与实际运行证据 | §26 |

## 明确的证据边界

v1.1 已纳入绝对时间、正定空间度量、零 shift、曲率静态能与旧作用的几何接口，不引入时间旅行。

几何动能示例仍标为条件模型。完整转子耦合、几何场演化、多最短路处理、拓扑成核率与状态映射没有被伪装成已经完成的规则。指定喉道族的最优半径不是完整平衡；移动压缩轮廓也不是自动获得的自由巡航解。

“主要受能源限制”“稳定虫洞”“自主移动泡”“跨星系工业网络”是需要进一步验证的目标，不是本次补丁自动证明的设备性能。

## 文件清单

```text
particle_kernel_v1.1.md
particle_kernel_v1.0.md
particle_kernel_v1.0_to_v1.1.patch
README_v1.1.md
MANIFEST.json
sources/
    Pasted_markdown_v1.0.upload.md
particle_kernel_v1.1_support/
    geometry_checks.py
    geometry_checks.json
```

`MANIFEST.json` 记录文件大小、SHA-256、结构检查与补丁往返核对结果；清单不包含其自身的哈希。

本次上传没有提供 `particle_kernel_v03.md` 或 v1.0 的支持脚本。正文中的相关数字明确标为原稿历史报告，本包没有伪造这些缺失文件。

## 复现本次几何检查

在本包根目录运行。需要 Python 3，以及 NumPy、SciPy、SymPy：

```sh
python -m pip install numpy scipy sympy
python particle_kernel_v1.1_support/geometry_checks.py
```

脚本输出并更新 `geometry_checks.json`，检查失败时返回非零退出码。本次运行结果为 14 项通过、0 项失败。具体运行环境保存在 JSON 中。

这些检查是代数恒等式、指定静态形状和有限样例，不是颗粒世界、几何场或拓扑变化的数值演化。某些检查的成功意味着反例得到确认，不意味着相应设备已经可用。

## 应用补丁且不覆盖 v1.0

包内 v1.1 已经是应用完成的文件，无需再运行以下操作。手动复现时，在副本或空目录中使用提供的 v1.0 正文和补丁，以支持 `--output` 的 `patch` 工具执行：

```sh
patch --output=particle_kernel_v1.1.md particle_kernel_v1.0.md < particle_kernel_v1.0_to_v1.1.patch
```

此写法把结果输出到新文件，保留输入的 v1.0。不要将带最外层四反引号的原始粘贴文件直接当作补丁基线；包内 `particle_kernel_v1.0.md` 已仅去除那层包装。

发布前已经在独立临时目录实际应用该补丁，所得文件与发布主文件逐字节一致。

## 校验交付包

在根目录运行以下标准库脚本，可核对清单中的每个文件：

```python
from pathlib import Path
import hashlib
import json

root = Path(".")
manifest = json.loads((root / "MANIFEST.json").read_text(encoding="utf-8"))
for entry in manifest["files"]:
    path = root / entry["path"]
    data = path.read_bytes()
    assert len(data) == entry["bytes"], f"文件大小不匹配：{path}"
    actual = hashlib.sha256(data).hexdigest()
    assert actual == entry["sha256"], f"文件哈希不匹配：{path}"
print("全部文件校验通过。")
```

若重新运行几何检查而改变了 JSON 的环境或浮点输出，原发布清单的对应哈希可能不再匹配；这不应被误解为原发布检查从未运行。
