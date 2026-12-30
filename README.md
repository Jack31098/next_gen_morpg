# next_gen_morpg

次世代 MORPG 设计项目。

## 自然规律元设计与版本归档

- [元设计 v1.0](docs/design/physics_meta_design_v1.0.md)（2026-12-24）以 16 种基础颗粒、固液气三态和化学反应为基础，检验空间排列、材料响应与玩家发明。
- [元设计 v0.7](docs/design/physics_meta_design_v0.7.md)：2026-11-02 修订的生成与验收规范，优先定义原创能力、简单操作、直接更新算子和有界计算，再展开必要材料与化学。
- [独立采样规范 v0.6-sampling.1](docs/design/physics_meta_design_v0.6_sampling.md)：2026-11-01 整理，以 v0.6 为基准，补齐独立生成候选所需背景、输入边界和交付要求。
- [元设计 v0.6-draft](docs/design/physics_meta_design_v0.6_draft.md)：2026-10-14 修订草案。
- [v0.5 → v0.6 逐章审查与修订说明](docs/design/physics_meta_design_v0.5_to_v0.6_review.md)。
- [元设计 v0.5](docs/design/physics_meta_design.md)：2026-09-18 修订；保留原文件名。
- [元设计 v0.4](docs/design/physics_meta_design_v0.4.md)：2026-09-12 修订，恢复自 Git blob `8e3702981af3960090fde30d395aadce80f14044`。
- [元设计 v0.3](docs/design/physics_meta_design_v0.3.md)：2026-09-12 修订，恢复自 Git blob `15e36e54747fac3fe8ac6126c31ac0a6eed81414`。
- [元设计 v0.2](docs/design/physics_meta_design_v0.2.md)：归档日期 2026-08-28，恢复自 Git blob `0c33050187a93ff7eb55b458b29068a9458dc440`。

各版元设计规定生成与验收方法，候选的原型与性能需要另行验证。不同版本分别归档，旧规范与候选不自动视为通过新版要求。

历史恢复说明（2026-11-02）：仓库最早的正式提交 `1391e6f` 已包含 v0.5；此前版本未出现在现有提交历史中，但本地对象库仍保留 v0.2、v0.3、v0.4 的未被提交引用的对象。本次按原始字节恢复为独立文件并纳入版本控制。元设计 v0.1 在已检查的本地目录、Git 历史及未引用对象中尚未找到，不能据此断言它已永久丢失。

## 候选世界

- [正式候选池](docs/design/candidates/README.md)
- [候选 001：织隙 / particle_kernel_v1.1](docs/design/candidates/001_zhixi/particle_kernel_v1.1.md)（2026-12-27 入池，2026-12-30 更新至 v1.1，待后续验收）

### 历史候选归档

- [统一自然规律图系：界流世界候选 0.1](docs/design/统一自然规律图系_界流世界_候选0.1.md)
- [界流世界逆向化学层：候选 0.2](docs/design/界流世界_逆向化学层_候选0.2.md)

候选世界的版本号与元设计规范的版本号分别计数。

## 其他设计与讨论归档

- [底层材料与化学规律：第一版实例化](docs/design/material_chemistry_first_instantiation.md)
- [玩家可交互物理规律系统](docs/design/player_interactable_physics_laws.md)
- [深层物理、科研发现与文明科技路径](docs/design/deep_physics_research_and_civilization_paths.md)
- [ChatGPT 分享对话原始归档：动态 NPC 平衡职业比例](docs/imports/chatgpt_shared_dynamic_npc_balance_professions.md)


