# 00_Spatial · 空间与楼层 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 00.01 · 00_Spatial::Storey · 楼层

Interface cues · 上下层、梁板与竖井

Category set · elevation levelHeight clearHeight boundary levels usage

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| General::Typical | 典型楼层 | space | — | IfcBuildingStorey |

## 00.02 · 00_Spatial::Space · 房间与空间

Interface cues · 楼层、围护与相邻空间

Category set · boundary clearHeight width depth bottom top area volume function occupancy finish

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Room::Internal | 室内房间 | space | — | IfcSpace.SPACE IfcSpace |
| Parking::Indoor | 室内停车空间 | space | — | IfcSpace.PARKING |

## 00.03 · 00_Spatial::Zone · 分区

Interface cues · 空间成员与分区边界

Category set · boundary fireZone function occupancy area children

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Functional::Fire | 防火分区空间范围 | space | — | IfcSpatialZone.FIRESAFETY |
| SpatialZone::General | 空间区域 | space | — | IfcSpatialZone |

## 00.04 · 00_Spatial::External · 室外空间

Interface cues · 建筑外界与室外地形

Category set · boundary elevation usage area surface

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| ExternalSpatialElement::General | 外部空间 | space | — | IfcExternalSpatialElement |

## 00.05 · 00_Spatial::Facility · 建筑与设施

Interface cues · 场地、楼层与分期

Category set · base orientation boundary levels height function coordSystem

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Facility::General | 设施 | space | — | IfcFacility |
| Bridge::General | 桥梁 | space | — | IfcBridge |
| Building::General | 建筑物 | space | — | IfcBuilding |
| MarineFacility::General | 海事设施 | space | — | IfcMarineFacility |
| Railway::General | 铁路 | space | align gauge | IfcRailway |
| Road::General | 道路 | space | — | IfcRoad |

## 00.06 · 00_Spatial::FacilityPart · 设施分段

Interface cues · 母设施、分段线与接口

Category set · startStation endStation boundary elevation function children

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| BridgePart::General | 桥梁分部 | space | — | IfcBridgePart |
| FacilityPartCommon::General | 通用设施分部 | space | — | IfcFacilityPartCommon |
| MarinePart::General | 海事设施分部 | space | — | IfcMarinePart |
| RailwayPart::General | 铁路分部 | space | align gauge | IfcRailwayPart |
| RoadPart::General | 道路分部 | space | — | IfcRoadPart |

## 00.07 · 00_Spatial::Site · 场地容器

Interface cues · 地块边界与建筑原点

Category set · boundary base elevation coordSystem orientation area

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| LandParcel::ProjectBoundary | 场地 | space | — | IfcSite |
