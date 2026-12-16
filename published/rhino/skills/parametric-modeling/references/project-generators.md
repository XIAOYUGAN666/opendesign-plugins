# Choose and extend project generators

The agent makes a local modeling decision using project evidence. The saved definition must replay the rule deterministically without calling the agent. A catalog suggests what to inspect. Select by evidence and variation, never just by classification, source, appearance or file name.

## Choose a method for each affected group

1. Identify actual geometry, constraints, source evidence, attachment conditions and intended level of detail. Separate held, measured, specified, derived and unresolved facts. Group only records with compatible sections, openings, terminals, contact, orientation and change behavior.
2. Preserve protected and out-of-scope originals. For attributes or rigid placement use the corresponding narrow route. For a real geometric change try an existing supported binding or a verified generator first. Simple section edits require unambiguous local frames and measured sections. Keep complex end cuts, cavities, skew joints, tapers and exceptions visible in the decision.
3. If an essential driver is missing, construct a local combination or an isolated native GH generator. Record its preconditions, applicable and excluded records, input keys and units, preserved features, links and failure behavior, component IDs, dependency versions, output roles and measurement. A local rule can be used for just one object. The project owns its dimensions, control ranges and installation-specific logic.
4. When evidence gives one solution, implement it within authorization. When the requested change has competing design interpretations, ask only for the consequential difference by affected group. A missing primitive is a modeling problem to solve before asking a design question.
5. Read actual output identities, shape, measurements and interfaces. If a result fails, locate the first faulty input, binding, operation or interface. Preserve valid independent work and isolate the failing dependency group. Never substitute scaling, metadata, a visual overlay or lost detail for the requested physical change.

## Functional rule families

These interface cues are localized project data. Combine families according to actual constraints. They describe engineering relationships to preserve, independent of the geometry primitive.

| Key and label | Evidence or inputs | Hold or reconcile | Outputs to inspect |
| --- | --- | --- | --- |
| anchor · 定位与保形 | 原始几何、插入点、旋转、约束面、来源 | 局部坐标、方向、宿主和表达精度 | 保留原形、位姿及允许的操作 |
| assembly · 装配与实例 | 原点、族型、子件、方向、镜像、数量、覆盖项 | 父子关系、共享原型、安装接头 | 实例、子件清单、变体和计数边界 |
| connect · 离散连接件 | 轴、直径、长度、端部、阵列与配合尺寸 | 服务对象、孔轴、接触面 | 单件、连接关系、孔与间隙 |
| corridor · 线形与沿线布置 | 线路、里程、横坡、纵坡、超高、横断面 | 站点、左右侧、接续与地形 | 连续线形、断面、区段及接缝 |
| datum · 基准与定位 | 原点、方向、标高序列、轴网间距、里程 | 坐标系、相对基准、单位 | 定位点线面、使用基准的对象 |
| device · 设备与末端 | 型录、外形、安装面、端口、安装高、检修范围 | 供需系统、朝向、连接端与安装面 | 设备位置、接口及维护包络 |
| flight · 高差与通行 | 起终标高、路径、平台、宽度、级数、坡度 | 上下层、总高、净空与边界 | 梯段或坡段、平台、扶手与净空 |
| joint · 节点与特征 | 关联对象、局部安装面、孔轴、板厚、孔群、间隙 | 主从件、偏心、空间和装配顺序 | 板件、孔槽、紧固件、冲突位置 |
| member · 沿路径成形 | 起终、路径、截面、转角、偏心、变截面站点 | 局部轴、固定边、端部与中间连接 | 实体、连续轴、端切与中间站 |
| opening · 宿主及开口 | 所在面、局部定位、宽高、轮廓、洞深、开启 | 洞边、墙顶、标高、方向、装填件 | 净洞、洞口扣减、窗门与周边 |
| pattern · 分格与阵列 | 边界、排布方向、固定数量或间距、边距、余量 | 端部、分缝、禁布区、例外编号 | 实例清单、增减、转角和收口 |
| plate · 板壳与分层面 | 边界、内环、厚度、参考面、法线、层次 | 宿主、固定面、周边支承 | 实体、基面、洞口与收边 |
| ref · 非实物参照 | 参照类型、来源、目标编号、几何或范围 | 与宿主的对应、显示、版本 | 参照几何或数据，不计为实物 |
| route · 网络与管段 | 端口坐标、路径、截面、坡度、弯曲半径、保温 | 系统归属、流向、净空、接驳约束 | 路由、接头、穿孔与支吊架 |
| shell · 屋面与自由曲面 | 边界、脊谷、控制点、曲率、坡度、厚度 | 檐口、屋面交界、落水点、支承线 | 面、壳、边梁、分片及排水关系 |
| space · 空间及容器 | 层级、基准标高、平面边界、净高、用途 | 所在设施、上下界、相邻空间 | 楼层与房间、净面积和净高 |
| terrain · 地形与土层 | 测点、等高线、边界、断裂线、分区、地层 | 坐标系、绝对标高、保留边界 | 地表、分层、挖填与接坡 |
| wall · 墙与隔断 | 基线、底顶约束、偏移、分层、厚度 | 内外侧、楼层、转角、墙接合 | 墙体、分层边界与洞口 |

## Profile 3.0 implementation vocabulary

Use only if the bound definition implements these forms or the task includes building compatible logic. These 26 primitives and two extension routes are reference behavior, not connector tools. Confirm local coordinates, units, rotation, array ordering and valid domains. A path or arc supplies a reference curve. A curved solid needs additional geometry operations.

| Form | Ordered dimensions or data |
| --- | --- |
| arc | mx my mz endX endY endZ |
| arch | length rise sectionWidth sectionHeight |
| array | width depth height count pitch |
| assembly | width depth height cols rows colGap rowGap |
| boltGrid | diameter length cols rows colGap rowGap |
| boundary | relative point triples |
| box | width depth height |
| compose | named parts in local coordinates |
| cylinder | diameter height |
| duct | endX endY endZ width height thickness |
| external | named ports in local coordinates |
| frame | width height frameWidth frameDepth glassThickness |
| grid | length pitch count |
| loft | [x,y,z,width,depth,angle] repeated for each horizontal station |
| louver | width depth thickness count pitch tilt |
| member | endX endY endZ sectionWidth sectionHeight |
| path | relative point triples |
| plate | width depth thickness holeDiameter holes holePitch |
| port | diameter length |
| profile | thickness then XY pairs |
| rail | length railHeight diameter count |
| ramp | width length height thickness |
| span | width depth height maxBay gap |
| steps | width tread riser steps |
| surface | four corner XYZ triples |
| sweep | sectionWidth sectionHeight then [x,y,z] repeated relative to origin |
| tube | endX endY endZ outerDiameter wallThickness |
| wall | width thickness height left sill openingWidth openingHeight |

The reference template's simple existing-solid edits cover recognized straight six-face members with a unique section frame and circular tubes with measured inner and outer circles and sufficient section data. Centered changes hold local midplanes or the tube axis. A fixed top face, asymmetric holes, variable sections, special cuts or different end conditions require a rule that actually preserves those features. For a curved member, recover the path and section stations, transport local frames, re-evaluate end cuts and attachments by station, then compare curvature, stations and held interfaces. Uniform stretching cannot preserve all of these.

### Reuse or compose

- Normalize `id, path, kind, fields, links`. Use `xyz` as the declared local origin and `dims` in the form's real order. In compatible definitions `bind` points to a zero-based slot such as `dims.0` or `xyz.2`. Use shared variables for genuine dependencies. A parent transform in profile 3.0 carries translation and Z rotation. Add explicit rules for other behavior.
- Use `project.methods` by RecordID and retain unrelated keys. Replacing an existing shape needs matching `path`, `guid`, measured `xyz` and `reason` in this profile. `inputs` supplies known values, `editable` declares applicability, `values` supplies overrides and `keep` protects originals. For a retained object use `attach` and `pivot` only with a confirmed target and rotation center. Do not let a parent relationship silently stand for a different mechanical constraint.
- For `compose`, give each part a persistent unique `key`, `form` and `dims`. Place relative to the local origin. Apply roll X, pitch Y, rotation Z in order. A `cut` refers to a previous single closed solid and must leave a single valid result. Use a custom generator for more complex cuts. Give separately counted or independently managed pieces their own records.
- A compatible expression may read `$name`, `@field`, `@start.0` or `@RecordID:field`. Resolve references and cycles before evaluation. The reference language uses only `sum sub mul div min max abs floor ceil`. Check dimensional consistency and zero divisors. Treat the input as data, never evaluate arbitrary text as code.

### Project-specific component

Use a supported native combination, an available project plugin, or an explicitly admitted scripted component. Confirm the actual component can be created, configured, persisted and solved. An available generic script tool alone does not prove this. Keep custom behavior in an editable local branch, isolated from the system directory. Use existing project ports where valid.

In profile 3.0 an `external` record declares stable `ports` and genuinely consumed fields. Read `extension.jobs`. Return one locally generated shape per current ticket, with the original tickets in `extension.keys` and geometry in `extension.shapes`. A ticket has the form `RecordID/port@parameter_hash`. Match current tree paths, item order and cardinality. Apply parent and placement transforms once downstream. Do not feed final output back into the same input. Read `extension.status` and affected branch diagnostics. A missing, duplicated or stale ticket blocks that group. Matching tickets also need shape evidence.

## Situations that require a choice

- A wall opening, window frame and shading may use one clear-width variable. Keep the selected jamb fixed and preserve a special unit's override. A curved host may instead need a local projected cut and frame generator.
- A new equipment position may allow rigid placement until the ports move. Recompute only connected ducts, transitions, openings and hangers that the project says follow. Preserve clearance and independently fixed ends. Flag an impossible connection instead of stretching fittings.
- A stair between held landings can derive riser height from a specified integer count. Keep landings and headroom constraints. Regenerate flights and guards with stable identities for surviving parts. A change to the landing layout may need a new flight topology.
- A panelized roof or facade can hold count or spacing, with different edge remainders. Use the known constraint and preserve named corners and exclusion zones. Record new or retired panels explicitly.
- Regrade a local site surface within surveyed breaklines and fixed tie-ins. Keep unaffected boundaries. On a route, preserve station direction, crossfall and the project coordinate basis.

Reuse these decisions as patterns. Each real project determines its own dimensions, constraints and implementation.
