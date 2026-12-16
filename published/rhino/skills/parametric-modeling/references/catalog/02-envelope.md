# 02_Envelope · 建筑围护 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 02.01 · 02_Envelope::Wall · 外墙

Interface cues · 楼板边、转角、门窗与饰面

Category set · thickness height curve bottom top side layerSet openingWidth openingHeight left sill uValue fireRating

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| ExteriorWall::Panelized | 预制板式外墙 | wall / opening plate | — | IfcWall |
| ExteriorWall::General | 墙 | wall / opening plate | — | IfcWall IfcWallStandardCase |

## 02.02 · 02_Envelope::Facade · 幕墙

Interface cues · 分格、竖梃、收边与锚固

Category set · width height maxBay gap panelWidth panelHeight rows cols layout margin boundary frameDepth

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| CurtainWall::Unitized | 单元式幕墙 | pattern / member plate assembly | — | IfcCurtainWall |
| CurtainPanel::Glazed | 幕墙玻璃面板 | plate / opening joint | glassThickness | IfcPlate.CURTAIN_PANEL |
| Framing::Mullion | 幕墙立梃 | member / joint pattern | profile sectionWidth sectionHeight | IfcMember.MULLION |
| CurtainWall::General | 幕墙 | pattern / member plate assembly | — | IfcCurtainWall |

## 02.03 · 02_Envelope::Roof · 屋面

Interface cues · 脊谷、支承、排水与天窗

Category set · boundary slope eaveHeight ridgeHeight overhang thickness drain controlNet layerSet

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| General::Flat | 平屋顶整体 | shell / plate pattern member | — | IfcRoof.FLAT_ROOF |
| General::Gable | 双坡屋顶整体 | shell / plate pattern member | — | IfcRoof.GABLE_ROOF IfcRoof |

## 02.04 · 02_Envelope::Covering · 外围护层

Interface cues · 基层、搭接、防水收口

Category set · thickness layerSet boundary offset layout panelWidth panelHeight jointWidth thermal

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| RoofCovering::MetalSheet | 金属屋面覆层 | plate / opening joint | overhang pitch | IfcCovering.ROOFING IfcCovering |
| ExteriorFinish::Cladding | 外墙饰面 | plate / opening joint | — | IfcCovering.CLADDING |
| Insulation::External | 独立表达的保温层 | plate / opening joint | — | IfcCovering.INSULATION |
| Waterproofing::Membrane | 防水膜 | plate / opening joint | — | IfcCovering.MEMBRANE |

## 02.05 · 02_Envelope::Door · 外门

Interface cues · 墙洞、门槛与开启空间

Category set · width height clearWidth clearHeight frameWidth frameDepth leafCount handing openAngle fireRating uValue

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| ExteriorDoor::Hinged | 外平开门 | opening / wall plate joint | — | IfcDoor.DOOR |
| ExteriorDoor::General | 门 | opening / wall plate joint | — | IfcDoor |

## 02.06 · 02_Envelope::Window · 窗

Interface cues · 墙洞、窗台与遮阳

Category set · width height sill left frameWidth frameDepth glassThickness handing openAngle leafCount uValue

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| ExteriorWindow::Fixed | 固定外窗 | opening / wall plate joint | — | IfcWindow.WINDOW |
| RoofWindow::Skylight | 天窗 | opening / wall plate joint | tilt clearance | IfcWindow.SKYLIGHT |
| ExteriorWindow::General | 窗 | opening / wall plate joint | — | IfcWindow |

## 02.07 · 02_Envelope::ShadingDevice · 遮阳

Interface cues · 立面、开窗、边缘间距

Category set · pitch count depth tilt length offset orientation layout

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Louver::Horizontal | 水平遮阳百叶 | pattern / member plate assembly | — | IfcShadingDevice |

## 02.08 · 02_Envelope::Exhaust · 烟道

Interface cues · 屋面、井道与排气口

Category set · diameter height wallThickness curve top clearance

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Chimney::General | 烟囱 | anchor | — | IfcChimney |
