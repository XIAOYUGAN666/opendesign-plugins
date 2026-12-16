# 03_Interior · 室内与家具 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 03.01 · 03_Interior::Partition · 内隔墙

Interface cues · 房间、吊顶与门洞

Category set · thickness height curve bottom top layerSet acoustic fireRating openingWidth openingHeight

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| InteriorWall::Movable | 活动隔墙 | wall / opening plate | — | IfcWall.MOVABLE |
| InteriorWall::Fixed | 固定隔墙 | wall / opening plate | — | IfcWall.PARTITIONING |

## 03.02 · 03_Interior::Door · 内门

Interface cues · 隔墙、地坪和开启空间

Category set · width height leafCount clearWidth frameWidth handing openAngle fireRating acoustic travel gap

Frequent candidates · width height leafCount clearWidth frameWidth handing openAngle fireRating acoustic

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| InteriorDoor::Sliding | 室内推拉门 | opening / wall plate joint | — | IfcDoor.DOOR |

## 03.03 · 03_Interior::Covering · 吊顶与饰面

Interface cues · 基层、收口与机电末端

Category set · thickness elevation boundary offset module jointWidth finish pattern

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Ceiling::Suspended | 吊顶 | plate / opening joint | hangLength clearHeight | IfcCovering.CEILING |
| FloorFinish::Tile | 地砖面层 | plate / opening joint | — | IfcCovering.FLOORING |

## 03.04 · 03_Interior::Furniture · 家具

Interface cues · 房间、墙面、开启与通道

Category set · width depth height count orientation clearance spec

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Seating::Chair | 座椅 | anchor | — | IfcFurniture.CHAIR IfcFurniture |
| Storage::Cabinet | 系统柜体 | anchor | — | IfcSystemFurnitureElement |
| SystemFurnitureElement::General | 系统家具构件 | anchor | — | IfcSystemFurnitureElement |

## 03.05 · 03_Interior::AssemblyPart · 配套组合件

Interface cues · 承托件、连接与组合边界

Category set · width height thickness start end mount pitch

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Panel::Horizontal | 配套组合件水平板 | plate / opening joint | — | IfcBuildingElementPart |
| Rail::SupportRail | 配套组合件托条 | member / joint pattern | profile sectionWidth sectionHeight | IfcBuildingElementPart |

## 03.06 · 03_Interior::Furnishing · 陈设

Interface cues · 房间、安装面与检修空间

Category set · width depth height base spec clearance mount

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| FurnishingElement::General | 陈设构件 | anchor | — | IfcFurnishingElement |
