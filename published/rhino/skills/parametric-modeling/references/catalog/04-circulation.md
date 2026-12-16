# 04_Circulation · 交通与防护 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 04.01 · 04_Circulation::Stair · 楼梯

Interface cues · 上下楼层、平台、净空与栏杆

Category set · steps tread riser width bottom top landing clearHeight turn

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| General::Spiral | 整体螺旋楼梯 | flight / pattern member | radius clearWidth | IfcStair.SPIRAL_STAIR IfcStair |
| Flight::Straight | 直梯段 | flight / pattern member | — | IfcStairFlight.STRAIGHT |
| Landing::Intermediate | 梯间平台 | plate / opening joint | length elevation thickness | IfcSlab.LANDING |
| Flight::General | 梯段 | flight / pattern member | — | IfcStairFlight |

## 04.02 · 04_Circulation::Ramp · 坡道

Interface cues · 高差、入口平台与边界

Category set · slope clearWidth thickness start end length bottom top landing crossSlope

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| General::Straight | 直跑坡道 | flight / pattern member | — | IfcRamp.STRAIGHT_RUN_RAMP IfcRamp |
| Flight::General | 坡段 | flight / pattern member | — | IfcRampFlight |

## 04.03 · 04_Circulation::Railing · 栏杆与扶手

Interface cues · 梯段、平台、端部与立柱

Category set · railHeight guardGap count length pitch curve profile offset diameter

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Guard::General | 防护栏杆 | member / joint pattern | — | IfcRailing.GUARDRAIL IfcRailing |
| Handrail::WallMounted | 靠墙扶手 | member / joint pattern | — | IfcRailing.HANDRAIL |

## 04.04 · 04_Circulation::Transport · 垂直运输

Interface cues · 井道、层站、门区与机房

Category set · travel stops carWidth carDepth clearWidth load speed clearance

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Lift::Passenger | 客梯 | device / route anchor | — | IfcTransportElement.ELEVATOR IfcTransportElement |
| Escalator::General | 自动扶梯 | device / route anchor | slope width | IfcTransportElement.ESCALATOR |

## 04.05 · 04_Circulation::Protection · 防护设施

Interface cues · 通行边界与固定点

Category set · length height thickness mount clearance

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| ImpactProtectionDevice::General | 防撞设施 | anchor | — | IfcImpactProtectionDevice |

## 04.06 · 04_Circulation::Signage · 标识导向

Interface cues · 通道、安装面与可视范围

Category set · signText width height elevation orientation viewDistance

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Sign::General | 标志 | anchor | — | IfcSign |
