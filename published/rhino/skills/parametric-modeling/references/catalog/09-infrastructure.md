# 09_Infrastructure · 基础设施 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 09.01 · 09_Infrastructure::Track · 轨道

Interface cues · 线形、轨枕、超高与接续

Category set · gauge cant align startStation endStation profile pitch

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Rail::General | 轨条 | corridor | — | IfcRail |
| TrackElement::General | 轨道构件 | corridor | — | IfcTrackElement |

## 09.02 · 09_Infrastructure::Marine · 水工设施

Interface cues · 水位基准、岸线与锚固

Category set · elevation draft length width load mount

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| MooringDevice::General | 系泊装置 | anchor | — | IfcMooringDevice |
| NavigationElement::General | 导航设施 | anchor | — | IfcNavigationElement |

## 09.03 · 09_Infrastructure::Civil · 土木设施

Interface cues · 线路、地形、区段与断面

Category set · align startStation endStation crossSlope boundary profile

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| CivilElement::General | 土木构件（已弃用） | corridor | — | IfcCivilElement |

## 09.04 · 09_Infrastructure::Transport · 交通设备

Interface cues · 行驶路径与通行包络

Category set · width height length clearance speed load

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Vehicle::General | 车辆 | corridor | — | IfcVehicle |
