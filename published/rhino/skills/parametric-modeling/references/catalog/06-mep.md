# 06_MEP · 机电与能源 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 06.01 · 06_MEP::HVAC · 暖通空调

Interface cues · 风道、冷热源和检修空间

Category set · portSize airFlow pressure temperature power insulation service maintenance

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Duct::Rectangular | 矩形刚性风管 | route / device joint | width height profile curve bendRadius | IfcDuctSegment.RIGIDSEGMENT |
| DuctFitting::Elbow | 风管弯头 | route / device joint | width height profile curve bendRadius turn | IfcDuctFitting.BEND |
| Fan::General | 风机 | device / route anchor | fanSpeed width depth height | IfcFan |
| Chiller::General | 冷水机组 | device / route anchor | cooling flow width depth height | IfcChiller |
| AirTerminal::Diffuser | 散流器 | device / route anchor | width height elevation mount | IfcAirTerminal.DIFFUSER |
| AirToAirHeatRecovery::General | 空气热回收器 | device / route anchor | efficiency | IfcAirToAirHeatRecovery |
| Boiler::General | 锅炉 | device / route anchor | — | IfcBoiler |
| Burner::General | 燃烧器 | device / route anchor | — | IfcBurner |
| Coil::General | 盘管 | device / route anchor | rows flow | IfcCoil |
| Condenser::General | 冷凝器 | device / route anchor | — | IfcCondenser |
| CooledBeam::General | 冷梁 | device / route anchor | — | IfcCooledBeam |
| CoolingTower::General | 冷却塔 | device / route anchor | — | IfcCoolingTower |
| EvaporativeCooler::General | 蒸发式冷却器 | device / route anchor | — | IfcEvaporativeCooler |
| Evaporator::General | 蒸发器 | device / route anchor | — | IfcEvaporator |
| HeatExchanger::General | 换热器 | device / route anchor | efficiency | IfcHeatExchanger |
| Humidifier::General | 加湿器 | device / route anchor | — | IfcHumidifier |
| TubeBundle::General | 管束 | device / route anchor | outerDiameter wallThickness | IfcTubeBundle |
| UnitaryEquipment::General | 一体式设备 | device / route anchor | — | IfcUnitaryEquipment |
| AirTerminalBox::General | 风量调节箱 | device / route anchor | width height elevation mount | IfcAirTerminalBox |
| Damper::General | 风阀 | device / route anchor | — | IfcDamper |
| DuctFitting::General | 风管配件 | route / device joint | width height profile curve bendRadius turn | IfcDuctFitting |
| Compressor::General | 压缩机 | device / route anchor | — | IfcCompressor |
| Duct::General | 风管段 | route / device joint | width height profile curve bendRadius | IfcDuctSegment |
| AirTerminal::General | 风口及空气末端 | device / route anchor | width height elevation mount | IfcAirTerminal |
| SpaceHeater::General | 供暖末端 | device / route anchor | efficiency | IfcSpaceHeater |
| DuctSilencer::General | 风管消声器 | device / route anchor | width height profile curve bendRadius | IfcDuctSilencer |

## 06.02 · 06_MEP::Plumbing · 给排水与管路

Interface cues · 立管、接口和穿孔

Category set · outerDiameter wallThickness slope invert flow pressure medium portSize insulation

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Pipe::ColdWater | 冷水管段 | route / device joint | curve start end bendRadius | IfcPipeSegment |
| Pipe::WasteWater | 污水管段 | route / device joint | curve start end bendRadius | IfcPipeSegment |
| PipeFitting::Tee | 三通 | route / device joint | turn bendRadius curve start end | IfcPipeFitting.JUNCTION |
| Valve::General | 阀门 | device / route anchor | diameter flowDirection setPoint | IfcValve |
| Pump::General | 水泵 | device / route anchor | head power width depth height | IfcPump |
| SanitaryTerminal::Basin | 洗手盆 | device / route anchor | — | IfcSanitaryTerminal.WASHHANDBASIN |
| DistributionChamberElement::General | 检查井室 | device / route anchor | — | IfcDistributionChamberElement |
| PipeFitting::General | 管道配件 | route / device joint | turn bendRadius curve start end | IfcPipeFitting |
| Pipe::General | 管段 | route / device joint | curve start end bendRadius | IfcPipeSegment |
| Tank::General | 储罐 | device / route anchor | volume height diameter | IfcTank |
| LiquidTerminal::General | 液体末端 | device / route anchor | — | IfcLiquidTerminal |
| SanitaryTerminal::General | 卫生器具 | device / route anchor | — | IfcSanitaryTerminal |
| StackTerminal::General | 立管末端 | device / route anchor | — | IfcStackTerminal |
| WasteTerminal::General | 排污末端 | device / route anchor | — | IfcWasteTerminal |
| Interceptor::General | 截留器 | device / route anchor | — | IfcInterceptor |

## 06.03 · 06_MEP::FireProtection · 消防

Interface cues · 服务分区、管网与遮挡

Category set · portSize flow pressure coverage pitch elevation mount

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Suppression::Sprinkler | 自动喷水灭火喷头 | device / route anchor | clearance | IfcFireSuppressionTerminal.SPRINKLER |
| Suppression::Hydrant | 消火栓 | device / route anchor | — | IfcFireSuppressionTerminal.FIREHYDRANT |
| Suppression::General | 消防灭火末端 | device / route anchor | — | IfcFireSuppressionTerminal |

## 06.04 · 06_MEP::Electrical · 电气

Interface cues · 配电回路、线槽及维修空间

Category set · voltage current power circuit capacity ip portSize

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| CableSegment::Power | 动力电缆 | route / device joint | rise diameter prestress curve length bendRadius | IfcCableSegment |
| CableCarrierSegment::Tray | 电缆桥架 | route / device joint | rise diameter prestress curve length bendRadius width height | IfcCableCarrierSegment.CABLETRAYSEGMENT |
| DistributionBoard::General | 配电盘 | device / route anchor | width depth height | IfcDistributionBoard.DISTRIBUTIONBOARD IfcDistributionBoard IfcElectricDistributionBoard |
| ProtectiveDeviceTrippingUnit::General | 保护脱扣单元 | device / route anchor | — | IfcProtectiveDeviceTrippingUnit |
| ElectricGenerator::General | 发电机 | device / route anchor | — | IfcElectricGenerator |
| ElectricMotor::General | 电动机 | device / route anchor | fanSpeed | IfcElectricMotor |
| MotorConnection::General | 电机连接装置 | device / route anchor | fanSpeed | IfcMotorConnection |
| Transformer::General | 变压器 | device / route anchor | — | IfcTransformer |
| ElectricTimeControl::General | 电气时间控制器 | device / route anchor | — | IfcElectricTimeControl |
| ProtectiveDevice::General | 保护装置 | device / route anchor | — | IfcProtectiveDevice |
| SwitchingDevice::General | 开关装置 | device / route anchor | — | IfcSwitchingDevice |
| CableCarrierFitting::General | 线缆载体配件 | route / device joint | rise diameter prestress turn bendRadius curve length | IfcCableCarrierFitting |
| CableFitting::General | 线缆接头 | route / device joint | rise diameter prestress turn bendRadius curve length | IfcCableFitting |
| JunctionBox::General | 接线盒 | device / route anchor | — | IfcJunctionBox |
| CableCarrierSegment::General | 线缆载体段 | route / device joint | rise diameter prestress curve length bendRadius | IfcCableCarrierSegment |
| CableSegment::General | 线缆段 | route / device joint | rise diameter prestress curve length bendRadius | IfcCableSegment |
| ElectricFlowStorageDevice::General | 储电装置 | device / route anchor | — | IfcElectricFlowStorageDevice |
| ElectricAppliance::General | 用电器具 | device / route anchor | — | IfcElectricAppliance |
| Outlet::General | 插座 | device / route anchor | — | IfcOutlet |
| ElectricFlowTreatmentDevice::General | 电能处理设备 | device / route anchor | — | IfcElectricFlowTreatmentDevice |

## 06.05 · 06_MEP::Lighting · 照明

Interface cues · 吊顶、控制区与回路

Category set · flux colorTemp width depth height count beamAngle power pitch elevation circuit mount

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| LightFixture::General | 灯具 | device / route anchor | — | IfcLightFixture |
| Lamp::General | 光源 | device / route anchor | — | IfcLamp |

## 06.06 · 06_MEP::Communication · 通讯

Interface cues · 设备机房、端口与信号覆盖

Category set · protocol address coverage signal power mount

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Appliance::General | 通信设备 | device / route anchor | — | IfcCommunicationsAppliance |
| AudioVisualAppliance::General | 影音设备 | device / route anchor | — | IfcAudioVisualAppliance |
| MobileTelecommunicationsAppliance::General | 移动通信设备 | device / route anchor | — | IfcMobileTelecommunicationsAppliance |
| Signal::General | 信号装置 | device / route anchor | — | IfcSignal |

## 06.07 · 06_MEP::Control · 自控系统

Interface cues · 受控设备、采集点与控制回路

Category set · address signal protocol range setPoint power port

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Sensor::Temperature | 温度传感器 | device / route anchor | unit | IfcSensor.TEMPERATURESENSOR |
| DistributionControlElement::General | 控制构件 | device / route anchor | — | IfcDistributionControlElement |
| Actuator::General | 执行器 | device / route anchor | travel | IfcActuator |
| Alarm::General | 报警器 | device / route anchor | — | IfcAlarm |
| Controller::General | 控制器 | device / route anchor | — | IfcController |
| FlowInstrument::General | 流量仪表 | device / route anchor | — | IfcFlowInstrument |
| Sensor::General | 传感器 | device / route anchor | unit | IfcSensor |
| UnitaryControlElement::General | 一体式控制单元 | device / route anchor | — | IfcUnitaryControlElement |

## 06.08 · 06_MEP::Energy · 能源设备

Interface cues · 支架、屋面、接线与遮挡

Category set · power efficiency capacity orientation tilt count gap

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| SolarDevice::Photovoltaic | 光伏组件 | pattern / member plate assembly | series panelWidth panelHeight | IfcSolarDevice.SOLARPANEL |
| EnergyConversionDevice::General | 能量转换设备 | device / route anchor | — | IfcEnergyConversionDevice |
| Engine::General | 发动机 | device / route anchor | — | IfcEngine |
| SolarDevice::General | 太阳能装置 | pattern / member plate assembly | — | IfcSolarDevice |

## 06.09 · 06_MEP::Medical · 医用设备

Interface cues · 服务房间、医气、供电与维护

Category set · spec power medium pressure portSize maintenance mount

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| MedicalDevice::General | 医疗装置 | device / route anchor | — | IfcMedicalDevice |

## 06.10 · 06_MEP::Distribution · 输配系统

Interface cues · 源端、分支、终端与设备

Category set · service portSize flowDirection medium pressure flow capacity

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| DistributionElement::General | 配套设施构件 | device / route anchor | — | IfcDistributionElement |
| DistributionFlowElement::General | 流体及输配构件 | device / route anchor | — | IfcDistributionFlowElement |
| FlowController::General | 流量控制部件 | device / route anchor | — | IfcFlowController |
| FlowFitting::General | 流路配件 | route / device joint | turn bendRadius | IfcFlowFitting |
| FlowMovingDevice::General | 流体输送设备 | device / route anchor | — | IfcFlowMovingDevice |
| FlowSegment::General | 输配管段 | route / device joint | — | IfcFlowSegment |
| FlowStorageDevice::General | 储存装置 | device / route anchor | — | IfcFlowStorageDevice |
| FlowTerminal::General | 输配终端 | device / route anchor | — | IfcFlowTerminal |
| FlowTreatmentDevice::General | 流体处理设备 | device / route anchor | — | IfcFlowTreatmentDevice |

## 06.11 · 06_MEP::Metering · 计量仪表

Interface cues · 测点、前后管段与信号

Category set · range unit medium flowDirection portSize protocol

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| FlowMeter::General | 流量计 | device / route anchor | — | IfcFlowMeter |

## 06.12 · 06_MEP::Conveying · 输送设备

Interface cues · 起终站、支架与通道

Category set · curve width length speed capacity power clearance

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| ConveyorSegment::General | 输送机段 | route / device joint | — | IfcConveyorSegment |

## 06.13 · 06_MEP::Treatment · 处理与过滤

Interface cues · 进出口、检修口与耗材更换

Category set · filterGrade flow pressure power portSize maintenance

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Filter::General | 过滤器 | device / route anchor | — | IfcFilter |
