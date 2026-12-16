# 90_Reference · 定位与参照 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 90.01 · 90_Reference::Feature · 洞口与特征

Interface cues · 宿主、扣减对象与填充件

Category set · width height depth contact normal offset boundary

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Opening::Through | 贯通洞口特征 | opening / wall plate joint | openingWidth openingHeight left sill | IfcOpeningElement.OPENING |
| Opening::Recess | 凹槽特征 | opening / wall plate joint | openingWidth openingHeight left sill | IfcOpeningElement.RECESS |
| PlateSlotGuide::InclinedBeam | 斜梁插板槽位参考体 | joint / connect pattern | batter start end profile slotWidth slotDepth | — |
| PlateSlotGuide::RoofBeam | 屋面梁插板槽位参考体 | joint / connect pattern | slotWidth slotDepth | — |
| ProjectionElement::General | 凸出特征 | joint / connect pattern | — | IfcProjectionElement |
| Opening::General | 开口 | opening / wall plate joint | openingWidth openingHeight left sill | IfcOpeningElement |
| VoidingFeature::General | 扣减特征 | joint / connect pattern | — | IfcVoidingFeature |
| SurfaceFeature::General | 表面特征 | joint / connect pattern | — | IfcSurfaceFeature |

## 90.02 · 90_Reference::Connectivity · 接口与端口

Interface cues · 端口所属设备与连接对象

Category set · diameter length port service portSize direction flowDirection base

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Port::General | 设备或管网连接端口 | ref | — | IfcDistributionPort |

## 90.03 · 90_Reference::Guide · 轴网与基准

Interface cues · 项目原点和定位对象

Category set · length base direction pitch count start end curve spacing

Frequent candidates · length base direction pitch count start end curve

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Grid::General | 轴网 | datum | — | IfcGrid |
| Axis::GridLine | 独立辅助轴线 | datum | — | — |

## 90.04 · 90_Reference::Documentation · 注释与标记

Interface cues · 被标注对象、视图与比例

Category set · text scale reference base orientation

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Annotation::General | 标记与注释 | ref | — | IfcAnnotation |

## 90.05 · 90_Reference::AnalysisMember · 分析构件参照

Interface cues · 物理构件与分析引用

Category set · reference curve start end profile eccentricity boundary

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| StructuralCurveMember::General | 关联分析杆件 | ref | — | IfcStructuralCurveMember |
| StructuralCurveMemberVarying::General | 变截面曲线分析构件 | ref | — | IfcStructuralCurveMemberVarying |
| StructuralSurfaceMember::General | 曲面分析构件 | ref | normal | IfcStructuralSurfaceMember |
| StructuralSurfaceMemberVarying::General | 变截面曲面分析构件 | ref | normal | IfcStructuralSurfaceMemberVarying |

## 90.06 · 90_Reference::Clearance · 净空包络

Interface cues · 服务对象与检修路径

Category set · width depth height boundary clearance offset

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Maintenance::Equipment | 设备检修净空 | ref | — | IfcVirtualElement.CLEARANCE |

## 90.07 · 90_Reference::SpatialBoundary · 空间分界

Interface cues · 相邻空间与物理边界

Category set · boundary normal side reference

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| VirtualElement::General | 虚拟构件 | ref | — | IfcVirtualElement |

## 90.08 · 90_Reference::Positioning · 定位与里程

Interface cues · 线形、路线与定位对象

Category set · align station base offset direction chainage

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| LinearElement::General | 线性构件 | datum | — | IfcLinearElement |
| LinearPositioningElement::General | 线性定位构件 | datum | — | IfcLinearPositioningElement |
| Alignment::General | 线形 | datum | — | IfcAlignment |
| Referent::General | 参照点 | datum | — | IfcReferent |

## 90.09 · 90_Reference::Alignment · 线形

Interface cues · 相邻曲线、纵断与超高

Category set · startStation endStation radius slope cant crossSlope curve

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| AlignmentCant::General | 超高线形 | datum | — | IfcAlignmentCant |
| AlignmentHorizontal::General | 平面线形 | datum | — | IfcAlignmentHorizontal |
| AlignmentSegment::General | 线形分段 | datum | — | IfcAlignmentSegment |
| AlignmentVertical::General | 纵断面线形 | datum | — | IfcAlignmentVertical |

## 90.10 · 90_Reference::AnalysisAction · 作用参照

Interface cues · 分析对象、工况和引用版本

Category set · target value unit direction station boundary

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| StructuralCurveAction::General | 曲线作用 | ref | start end curve | IfcStructuralCurveAction |
| StructuralLinearAction::General | 线性作用 | ref | — | IfcStructuralLinearAction |
| StructuralPointAction::General | 点作用 | ref | — | IfcStructuralPointAction |
| StructuralSurfaceAction::General | 曲面作用 | ref | normal | IfcStructuralSurfaceAction |
| StructuralPlanarAction::General | 平面作用 | ref | — | IfcStructuralPlanarAction |

## 90.11 · 90_Reference::AnalysisReaction · 反力参照

Interface cues · 外部结果、支点与版本

Category set · target value unit direction station boundary

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| StructuralCurveReaction::General | 曲线反力 | ref | start end curve | IfcStructuralCurveReaction |
| StructuralPointReaction::General | 点反力 | ref | — | IfcStructuralPointReaction |
| StructuralSurfaceReaction::General | 曲面反力 | ref | normal | IfcStructuralSurfaceReaction |

## 90.12 · 90_Reference::AnalysisConnection · 分析连接参照

Interface cues · 分析节点与实体映射

Category set · target reference base restraint direction boundary

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| StructuralCurveConnection::General | 曲线连接 | ref | start end curve | IfcStructuralCurveConnection |
| StructuralPointConnection::General | 点连接 | ref | — | IfcStructuralPointConnection |
| StructuralSurfaceConnection::General | 曲面连接 | ref | normal | IfcStructuralSurfaceConnection |

## 90.13 · 90_Reference::Axis · 构件轴线

Interface cues · 实物编号、轴线方向和断面

Category set · reference start end curve offset roll

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Member::Straight | 直杆轴线 | datum | — | — |
| Member::Faceted | 折面构件轴线 | datum | — | — |
| Rail::Straight | 托条轴线 | datum | — | — |
