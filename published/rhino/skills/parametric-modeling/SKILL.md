---
name: parametric-modeling
description: 在 Rhino 从零新建模型或把已有模型参数化重建时使用。确定单位、基准和可编辑参数，用 Grasshopper 生成并核对真实 Rhino 对象，按任务组织建筑表达或其他交付。
metadata:
  display-name: 参数化建模
---

# 参数化建模

在首次写入前从用户请求确定建模范围、目的、交付深度和当前原生目标。用 [参数化模型标准](references/parametric-model-standard.md) 组织模型。涉及建筑时读 [建筑建模](references/architectural-modeling.md)，按项目阶段选定适用构造和表达。

## 确定输入

先运行 `list_rhino_instances`，按用户指明的文档或实例选择目标。一个候选时可直接使用。多个候选无法区分时，询问目标。目标 Bridge 为 `stopped` 时，调用 `start_rhino_bridge`；通常省略端口，让系统分配。用 `get_context(rhino_target={"instance_id": ...})` 回读 `rhino_document_id`，并在后续工程调用和派遣中传递 `rhino_target`。涉及已有 GH 定义时，从 `gh_get_document_info` 加入 `gh_document_id`；新建、打开、切换文档后重新回读。正常建模结束保留监听，停止和自检按用户任务处理。

- **从零新建**：从文字、草图、尺寸或设计资料整理固定基准、可变输入和派生关系。对暂用值记录依据。影响形体或交付的未决条件用当前对话机制澄清。
- **已有模型重建**：先让 Rhino 角色按 [已有模型重建](references/rebuild-existing-model.md) 盘点，交回可追溯的测量与重建范围。把原件用于比对，明确新的 Rhino/GH 目标。
- **修改已配对的模型**：核对用户选定的目标、工程构件 ID、上次确认的字段和实际当前值。以已确认的前后差异驱动 GH 参数，按用户意图写入并保存相应模型。

## 组织角色

以下派遣顺序由主智能体执行。收到已分派任务的角色按自身职责完成操作，把真实结果回交主智能体。

首次派遣使用当前角色目录给出的完整角色 ID。OpenDesign 官方安装中的两个 ID 是 `rhino@official:rhino-modeler` 和 `rhino@official:grasshopper-builder`。已有任务用其返回的任务名称续派。确认上游读回后再派发依赖写入。小批数据可随任务传递；较大数据先验证接收方能够读取再扩大范围。

1. **派 Rhino 建模角色 `rhino-modeler`** 核对 Rhino 文档、单位、公差、坐标、图层、目标构件与测量依据。重建时交回源对象与构件清单，新建时交回当前目标与可用定位基准。
2. **派 Grasshopper 角色 `grasshopper-builder`** 按已确认的设计输入、规则和稳定构件 ID 建图或改参，求解并读取输出。要求返回定义标识、参数名和当前值、实际输出端口、构件 ID、预期尺寸及警告、定义保存状态。涉及结构转换或回传时按[结构交接](references/engineering-handoff.md)组织证据和版本。
3. **续派 `rhino-modeler`** 核对 Rhino 和 GH 的活动文档 ID。按输出实例、端口、分支和项的位置，用 `gh_apply_outputs` 将已求解的几何写入或更新为真实 Rhino 对象。要求返回目标文档、构件与对象对应、属性、独立量测及保存结果。
4. **核对交付**：与两侧回执对照，按 [模型验证](references/verify-model.md) 恢复或重开并读回。改参任务给出旧值、新值、应改变和应保持的对象。出现错配、未确认写入或部分完成时，先查真实目标和结果，再续派相关工作。

多个任务共享一个 Rhino 实例时，写入按目标和依赖顺序进行。当前工具只能返回预览或求解状态时，标记仍待验证的实体写入环节。用户只请求查看、测量或其他局部操作时，按实际范围使用工具。
