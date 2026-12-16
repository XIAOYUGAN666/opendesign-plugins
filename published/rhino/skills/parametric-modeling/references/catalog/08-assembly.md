# 08_Assembly · 装配与预制 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 08.01 · 08_Assembly::Assembly · 装配体

Interface cues · 子件、接口、装配顺序与计量

Category set · prototype children base orientation mirror sequence count pitch profile jointType

Frequent candidates · prototype children base orientation mirror sequence count pitch

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Truss::Roof | 整体表达的屋架 | assembly / pattern anchor | — | IfcElementAssembly.TRUSS IfcElementAssembly |

## 08.02 · 08_Assembly::Component · 预制与部件

Interface cues · 接缝、吊点、宿主与安装方向

Category set · width height thickness rows cols colGap rowGap tolerance prototype jointType mirror

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Precast::Panel | 预制面板 | assembly / pattern anchor | gap sequence mount | IfcBuildingElementPart.PRECASTPANEL |
| BuildingElementPart::General | 建筑构件组成件 | assembly / pattern anchor | — | IfcBuildingElementPart |

## 08.03 · 08_Assembly::Element · 复合构件

Interface cues · 构成清单与主控对象

Category set · boundary profile length width height children

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| BuiltElement::General | 建成构件 | assembly / pattern anchor | — | IfcBuiltElement |

## 08.04 · 08_Assembly::Proxy · 专用部件

Interface cues · 原件、接口及证据范围

Category set · spec base orientation width height depth reference

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| BuildingElementProxy::General | 通用代理构件 | assembly / pattern anchor | — | IfcBuildingElementProxy |
