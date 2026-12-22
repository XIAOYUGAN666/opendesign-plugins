# 05_Connection · 连接与支承 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 05.01 · 05_Connection::Plate · 连接板

Interface cues · 安装面、孔轴、紧固件与槽

Category set · thickness width height boltDiameter holeDiameter holes holePitch edgeDistance contact jointType

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| ConnectionPlate::Plain | 无孔连接板 | joint / connect pattern | — | IfcPlate |
| ConnectionPlate::SingleHole | 单孔连接板 | joint / connect pattern | — | IfcPlate |
| ConnectionPlate::MultiHole | 多孔连接板 | joint / connect pattern | rows cols rowGap colGap | IfcPlate |
| Clevis::BraceClevis | 支撑双耳板 | joint / connect pattern | slotWidth axis | IfcPlate |
| EndPlate::BraceEndPlate | 支撑端板 | joint / connect pattern | — | IfcPlate |
| EndPlate::BeamEndPlate | 梁端板 | joint / connect pattern | — | IfcPlate |
| ColumnBasePart::BasePlate | 柱脚底板 | joint / connect pattern | — | IfcPlate.BASE_PLATE |
| ColumnBasePart::VerticalPlate | 柱脚竖板 | joint / connect pattern | — | IfcPlate |
| Stiffener::Joint | 节点加劲板 | joint / connect pattern | — | IfcPlate.STIFFENER_PLATE |
| ConnectionPlate::General | 板件 | joint / connect pattern | — | IfcPlate |

## 05.02 · 05_Connection::Fastener · 紧固与焊接

Interface cues · 孔、夹持厚度与安装面

Category set · diameter length thread count pitch axis embed tolerance

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Bolt::General | 普通螺栓 | connect | — | IfcMechanicalFastener.BOLT |
| Bolt::BraceBolt | 支撑螺栓 | connect | — | IfcMechanicalFastener.BOLT |
| Bolt::AnchorBolt | 锚栓 | connect | — | IfcMechanicalFastener.ANCHORBOLT |
| Screw::General | 螺钉 | connect | — | IfcMechanicalFastener.SCREW |
| Dowel::General | 销钉 | connect / pattern | — | IfcMechanicalFastener.DOWEL |
| Nail::General | 钉 | connect / pattern | — | IfcMechanicalFastener.NAIL |
| Plate::NailPlate | 齿板 | connect / plate pattern | width height thickness | IfcMechanicalFastener.NAILPLATE |
| Connector::Shear | 抗剪连接件 | connect / joint pattern | — | IfcMechanicalFastener.SHEARCONNECTOR |
| Bonding::Weld | 焊接连接 | connect | weldSize weldLength curve | IfcFastener.WELD |
| Bonding::General | 连接材料及紧固件 | connect | weldSize weldLength curve | IfcFastener |
| Mechanical::General | 机械紧固件 | connect | — | IfcMechanicalFastener |

## 05.03 · 05_Connection::Accessory · 连接配件

Interface cues · 杆件、连接板与节点中心

Category set · width depth height diameter contact jointType tolerance axis

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| NodeHub::RoofBeamHub | 屋面梁交汇节点中心筒 | joint / connect pattern | — | IfcDiscreteAccessory |
| NodeHub::BraceSleeve | 上层支撑节点套管 | joint / connect pattern | outerDiameter wallThickness | IfcDiscreteAccessory |
| Anchor::HoldDown | 抗拔件 | joint / connect pattern | embed | IfcDiscreteAccessory |
| Hanger::Joist | 搁栅吊件 | joint / connect | thickness | IfcDiscreteAccessory |
| Bearing::Seat | 承托件 | joint / connect | contact | IfcDiscreteAccessory |
| JointPlate::Concealed | 内插板 | plate / joint connect | thickness | IfcDiscreteAccessory |
| JointPlate::ColumnHead | 木柱柱顶多孔连接板 | joint / connect pattern | thickness holes holeDiameter | IfcPlate |
| JointPlate::RoofNodeComposite | 屋面交汇节点组合板 | joint / connect pattern | thickness holes holeDiameter | IfcDiscreteAccessory |

## 05.04 · 05_Connection::VibrationControl · 隔振与阻尼

Interface cues · 支承、安装点和变形空间

Category set · stiffness damping travel width height load restraint

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| VibrationDamper::General | 减振器 | joint / connect pattern | — | IfcVibrationDamper |
| VibrationIsolator::General | 隔振器 | joint / connect pattern | — | IfcVibrationIsolator |
