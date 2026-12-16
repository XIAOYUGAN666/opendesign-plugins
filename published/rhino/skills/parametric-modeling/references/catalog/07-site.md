# 07_Site · 场地与地形 · building profile 3.0

Locate a category by its stable address or name. The complete path is the category prefix followed by `::` and the leaf shown below. Use the common set in [Fields](fields.md), the category set and the leaf additions. Check the actual binding. A dash means no extra entry. A rule before the slash is the primary lead. After the slash are optional complementary or alternative leads. A lead does not select a generator. Rule keys refer to [Project generators](../project-generators.md). IFC candidates use `class.enum` or just a class. An IFC class listed without an enum does not prescribe a default type. Select only with evidence. See [Products](../ifc/products.md). Display labels and interface cues may be localized.

## 07.01 · 07_Site::Ground · 地表与地形

Interface cues · 测点、场地基准与接坡

Category set · boundary elevation surface breakline slope coordSystem

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Terrain::Existing | 现状地形 | terrain | — | IfcGeographicElement.TERRAIN |
| SiteSurface::ModelBase | 场地模型底面 | terrain | normal thickness | — |

## 07.02 · 07_Site::Pavement · 铺装与路缘

Interface cues · 路缘、排水与基层

Category set · thickness boundary layerSet elevation slope crossSlope jointWidth

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| General::Rigid | 刚性铺装 | plate / opening joint | — | IfcPavement.RIGID IfcPavement |
| Course::General | 铺筑层 | plate / opening joint | — | IfcCourse |
| Kerb::General | 路缘石 | plate / opening joint | — | IfcKerb |

## 07.03 · 07_Site::Landscape · 景观与种植

Interface cues · 地形、根系及地下设施

Category set · species height crown density pitch count boundary

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Planting::Tree | 树木 | anchor | — | IfcGeographicElement.VEGETATION |
| GeographicElement::General | 地理要素 | anchor | — | IfcGeographicElement |

## 07.04 · 07_Site::Earthworks · 土方

Interface cues · 原地形、设计面与边坡

Category set · boundary cutDepth fillDepth slope soil volume

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Fill::General | 填方 | terrain | — | IfcEarthworksFill |
| EarthworksElement::General | 土方构件 | terrain | — | IfcEarthworksElement |
| ReinforcedSoil::General | 加筋土 | terrain | — | IfcReinforcedSoil |
| EarthworksCut::General | 挖方 | terrain | — | IfcEarthworksCut |

## 07.05 · 07_Site::Geotechnical · 地质层与勘探

Interface cues · 地层、孔位、基底高程

Category set · depth top bottom soil surface boundary coordSystem

| Type::Subtype | Display label | Rule candidates | Leaf additions | IFC candidates |
| --- | --- | --- | --- | --- |
| Borehole::General | 钻孔 | terrain | diameter base | IfcBorehole |
| Geomodel::General | 地质模型 | terrain | — | IfcGeomodel |
| Geoslice::General | 地质切片 | terrain | — | IfcGeoslice |
| GeotechnicalStratum::General | 岩土层 | terrain | — | IfcGeotechnicalStratum |
