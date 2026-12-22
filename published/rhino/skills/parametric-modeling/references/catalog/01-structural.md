# 01_Structural · 结构与基础 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 01.01 · 01_Structural::Foundation · 基础与桩

Interface cues · 柱脚、地层和承台

Category set · baseWidth baseLength depth embed toe thickness profile cover

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Footing::Isolated | 独立基础 | plate / opening joint | — | IfcFooting.PAD_FOOTING |
| Footing::Strip | 条形基础 | plate / opening joint | — | IfcFooting.STRIP_FOOTING |
| Footing::PileCap | 承台 | plate / opening joint | diameter length batter | IfcFooting.PILE_CAP |
| Pile::Bored | 钻孔桩 | member / joint pattern | diameter length batter | IfcPile.BORED |
| DeepFoundation::General | 深基础 | plate / opening joint | — | IfcDeepFoundation |
| CaissonFoundation::General | 沉箱基础 | plate / opening joint | diameter wallThickness | IfcCaissonFoundation |
| Pile::General | 桩 | member / joint pattern | diameter length batter | IfcPile |
| Footing::General | 基础底座 | plate / opening joint | — | IfcFooting |

## 01.02 · 01_Structural::Column · 柱

Interface cues · 柱脚、柱头与楼层

Category set · sectionWidth sectionHeight start end profile roll eccentricity bottom top batter

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| General::Vertical | 直立柱 | member / joint pattern | outerDiameter wallThickness | IfcColumn.COLUMN IfcColumn |
| General::Inclined | 倾斜柱 | member / joint pattern | — | IfcColumn.COLUMN |

## 01.03 · 01_Structural::Beam · 梁

Interface cues · 支承点、板边、梁端与净高

Category set · sectionWidth sectionHeight curve pathLength start end profile roll anchor eccentricity overhang

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| FloorBeam::Straight | 直楼面梁 | member / joint pattern | — | IfcBeam.BEAM IfcBeam |
| RoofBeam::Straight | 直屋面梁 | member / joint pattern | — | IfcBeam.BEAM |
| RoofBeam::Curved | 弧形屋面梁 | member / joint pattern | radius rise controlNet twist | IfcBeam.BEAM |
| InclinedBeam::Straight | 直斜梁 | member / joint pattern | batter | IfcBeam.BEAM |
| Lintel::Straight | 直过梁 | member / joint pattern | — | IfcBeam.LINTEL |

## 01.04 · 01_Structural::Member · 杆件与支撑

Interface cues · 两端节点、路径和排布范围

Category set · profile start end curve roll eccentricity layout pitch count

Frequent candidates · sectionWidth sectionHeight profile start end curve roll eccentricity layout pitch count

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Brace::CircularTube | 圆管支撑 | member / joint pattern | outerDiameter wallThickness | IfcMember.BRACE IfcMember |
| Brace::SquareSection | 方截面支撑 | member / joint pattern | sectionWidth sectionHeight | IfcMember.BRACE |
| Brace::SquareTube | 已确认空心的方管支撑 | member / joint pattern | wallThickness sectionWidth sectionHeight | IfcMember.BRACE |
| RoofMember::Purlin | 檩条 | member / joint pattern | margin sectionWidth sectionHeight | IfcMember.PURLIN |
| RoofMember::Rafter | 椽子 | member / joint pattern | margin sectionWidth sectionHeight | IfcMember.RAFTER |
| RoofMember::Joist | 屋面木搁栅 | member / joint pattern | margin sectionWidth sectionHeight | IfcMember |
| TrussMember::Chord | 桁架弦杆 | member / joint pattern | jointType sectionWidth sectionHeight | IfcMember.CHORD |
| TrussMember::Web | 桁架腹杆 | member / joint pattern | jointType sectionWidth sectionHeight | IfcMember |
| FloorMember::Joist | 楼面搁栅 | member / joint pattern | margin sectionWidth sectionHeight | IfcMember |
| FloorMember::RimBoard | 边梁板 | member / joint pattern | sectionWidth sectionHeight | IfcMember |
| WallFrame::Stud | 墙骨柱 | member / opening joint pattern | sectionWidth sectionHeight | IfcMember.STUD |
| WallFrame::TopPlate | 顶梁板 | member / joint pattern | sectionWidth sectionHeight | IfcMember.PLATE |
| WallFrame::SolePlate | 底梁板 | member / joint pattern | sectionWidth sectionHeight | IfcMember.PLATE |
| FrameMember::Blocking | 横撑及隔挡 | member / joint pattern | sectionWidth sectionHeight | IfcMember |
| Brace::Diagonal | 斜向支撑 | member / joint pattern | sectionWidth sectionHeight | IfcMember.BRACE |
| GridMember::Reciprocal | 互承杆件 | member / joint pattern | jointType sectionWidth sectionHeight | IfcMember |
| ArchMember::Curved | 弧形拱肋 | member / joint | radius rise | IfcMember |
| Cable::Stay | 斜拉索 | member / joint pattern | rise diameter prestress length bendRadius sectionWidth sectionHeight | IfcMember.STAY_CABLE |

## 01.05 · 01_Structural::Wall · 结构墙

Interface cues · 上下板、边缘构件与洞口

Category set · thickness height curve anchor bottom top layerSet openingWidth openingHeight cover

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| BearingWall::Shear | 剪力墙 | wall / opening plate | — | IfcWall.SHEAR |
| BearingWall::Panel | 承重墙板 | wall / opening plate | layerSet orientation | IfcWall |
| WallFraming::Sheathing | 结构覆面板 | plate / opening pattern | layerSet orientation | IfcPlate |

## 01.06 · 01_Structural::Slab · 楼板与底板

Interface cues · 板边、支承与穿板洞口

Category set · thickness boundary elevation side slope layerSet cover

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| FloorSlab::Solid | 实心楼板 | plate / opening joint | — | IfcSlab.FLOOR |
| RoofSlab::Solid | 结构屋面板 | plate / opening joint | — | IfcSlab.ROOF IfcSlab |
| FloorSlab::Panel | 预制楼板单元 | plate / opening joint | orientation | IfcSlab.FLOOR |
| RoofSlab::Panel | 预制屋面板单元 | plate / opening joint | orientation | IfcSlab.ROOF |
| CompositeSlab::Topping | 组合板叠合层 | plate / opening joint | layerSet | IfcSlab |
| FoundationSlab::Raft | 筏板 | plate / opening joint | — | IfcSlab.BASESLAB |

## 01.07 · 01_Structural::Reinforcement · 钢筋与网片

Interface cues · 宿主边界、搭接和洞口

Category set · diameter spacing count cover curve bendRadius hookLength

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Bar::Main | 纵向主筋 | pattern / member plate assembly | — | IfcReinforcingBar.MAIN |
| Mesh::Welded | 焊接钢筋网 | pattern / member plate assembly | rowGap colGap | IfcReinforcingMesh |
| Bar::General | 钢筋 | pattern / member plate assembly | — | IfcReinforcingBar |
| Mesh::General | 钢筋网 | pattern / member plate assembly | rowGap colGap | IfcReinforcingMesh |

## 01.08 · 01_Structural::Prestressing · 预应力体系

Interface cues · 锚固端、转向与管道

Category set · curve diameter eccentricity prestress profile bendRadius

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Tendon::General | 预应力筋 | member / joint pattern | — | IfcTendon |
| TendonAnchor::General | 预应力锚具 | member / joint pattern | embed length | IfcTendonAnchor |
| TendonConduit::General | 预应力管道 | member / joint pattern | — | IfcTendonConduit |

## 01.09 · 01_Structural::Support · 支座

Interface cues · 支承面、反力方向和位移空间

Category set · bearingArea width depth height restraint travel stiffness

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Bearing::General | 支座 | anchor | — | IfcBearing |
