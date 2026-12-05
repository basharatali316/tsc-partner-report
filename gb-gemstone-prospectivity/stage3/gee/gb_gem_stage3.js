/**
 * Gilgit-Baltistan gemstone prospectivity — Stage 3 remote-sensing chain, Google Earth Engine (JavaScript).
 *
 * STATUS: NOT EXECUTED by the author (no Earth Engine credentials in the processing environment).
 * It mirrors the Python chain that WAS executed (stage3/scripts/*.py), so a client can reproduce or extend it in GEE.
 * Expect small numerical differences: GEE uses its own S2 collection, cloud masking and resampling.
 *
 * Inputs to upload as assets:
 *   - users/<you>/gb_aoi : stage1/gb_aoi.gpkg layer "aoi", exported to shapefile
 */
var aoi = ee.FeatureCollection('users/<you>/gb_aoi').geometry();
var CRS = 'EPSG:32643';

// ---------- 1. Sentinel-2 L2A snow-minimum composite (Aug–Oct, 2020–2025) ----------
function maskS2(img) {
  var scl = img.select('SCL');
  var ok = scl.eq(4).or(scl.eq(5));          // vegetation, bare rock/soil only (drops shadow, cloud, snow, water)
  return img.updateMask(ok).divide(10000)
            .select(['B2','B3','B4','B8A','B11','B12'])
            .copyProperties(img, ['system:time_start']);
}
var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(aoi)
  .filter(ee.Filter.calendarRange(8, 10, 'month'))
  .filter(ee.Filter.calendarRange(2020, 2025, 'year'))
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 15))
  .filter(ee.Filter.lt('SNOW_ICE_PERCENTAGE', 25))
  .map(maskS2);
var comp = s2.median().clip(aoi);

// Indices (same definitions as s2proc.py)
var B = function (b) { return comp.select(b); };
var ferric  = B('B4').divide(B('B2')).rename('ferric');                         // Fe3+ oxides
var ohco3   = B('B11').divide(B('B12')).rename('ohco3');                        // OH / CO3 (2.2–2.35 µm absorption)
var ferrous = B('B12').divide(B('B8A')).add(B('B3').divide(B('B4'))).rename('ferrous');
var gossan  = B('B11').divide(B('B4')).rename('gossan');
var ndvi    = comp.normalizedDifference(['B8A','B4']).rename('ndvi');

// ---------- 2. Terrain: Copernicus GLO-30, illumination mask ----------
var dem = ee.ImageCollection('COPERNICUS/DEM/GLO30').select('DEM').mosaic().clip(aoi);
var terrain = ee.Terrain.products(dem);
var cosi = ee.Terrain.hillshade(dem, 155, 48).divide(255).rename('cosi');     // approx. mean Aug–Oct sun
var valid = ndvi.lt(0.3).and(cosi.gt(0.2));

// Robust z-score over the AOI (median / MAD) — mirrors the Python chain
function robustZ(img, name) {
  var m = img.updateMask(valid);
  var med = ee.Number(m.reduceRegion({reducer: ee.Reducer.median(), geometry: aoi, scale: 120, maxPixels: 1e10, bestEffort: true}).values().get(0));
  var mad = ee.Number(m.subtract(med).abs().reduceRegion({reducer: ee.Reducer.median(), geometry: aoi, scale: 120, maxPixels: 1e10, bestEffort: true}).values().get(0)).multiply(1.4826);
  return m.subtract(med).divide(mad).rename(name + '_z');
}
var zstack = ee.Image.cat([robustZ(ferric,'ferric'), robustZ(ohco3,'ohco3'), robustZ(ferrous,'ferrous'), robustZ(gossan,'gossan')]);

// ---------- 3. ASTER L1T SWIR indices (pre-April 2008 only) ----------
// GEE ASTER/AST_L1T_003 provides DN; gains are scene properties (GAIN_COEFFICIENT_Bxx).
var aster = ee.ImageCollection('ASTER/AST_L1T_003')
  .filterBounds(aoi)
  .filterDate('2000-03-01', '2008-03-31')
  .filter(ee.Filter.calendarRange(7, 10, 'month'))
  .filter(ee.Filter.lt('CLOUDCOVER', 10))
  .filter(ee.Filter.and(ee.Filter.listContains('ORIGINAL_BANDS_PRESENT', 'B04'),
                        ee.Filter.listContains('ORIGINAL_BANDS_PRESENT', 'B09')));
function asterIdx(img) {
  // Radiance = (DN - 1) * gain coefficient; band-depth ratios are insensitive to the constant pi*d^2/ESUN*cos factor
  var rad = function (b) { return img.select(b).subtract(1).multiply(ee.Number(img.get('GAIN_COEFFICIENT_' + b))); };
  var b4 = rad('B04'), b5 = rad('B05'), b6 = rad('B06'), b7 = rad('B07'), b8 = rad('B08'), b9 = rad('B09');
  var ok = img.select(['B04','B05','B06','B07','B08','B09']).reduce(ee.Reducer.min()).gt(0)
             .focalMin({radius: 1200, units: 'meters'});                       // drop scene edges (Stage 3 QA)
  var aloh = b5.add(b7).divide(b6.multiply(2)).rename('alohRBD6');              // Al-OH 2.20 µm (muscovite, sericite)
  var mgoh = b7.add(b9).divide(b8.multiply(2)).rename('mgohRBD8');              // Mg-OH / CO3 2.33 µm
  var cli  = b6.divide(b8).multiply(b9.divide(b8)).rename('calciteCLI');        // Ninomiya (2003)
  return ee.Image.cat([aloh, mgoh, cli]).updateMask(ok);
}
// NOTE: the Python chain z-scores each scene and REJECTS scenes whose index z p99 > 10
// (the 2003-09-11 pass was rejected). Apply the same per-scene QC before mosaicking.
var asterIdxMosaic = aster.map(asterIdx).median().clip(aoi);

// ---------- 4. Display ----------
Map.centerObject(aoi, 7);
Map.addLayer(comp, {bands: ['B4','B3','B2'], min: 0.02, max: 0.35}, 'S2 true colour');
Map.addLayer(comp, {bands: ['B12','B8A','B3'], min: 0.02, max: 0.45}, 'S2 B12-B8A-B3');
Map.addLayer(zstack.select('ohco3_z'), {min: 0, max: 4, palette: ['000000','ff0000']}, 'OH/CO3 z');
Map.addLayer(zstack.select('ferric_z'), {min: 0, max: 4, palette: ['000000','00ff00']}, 'ferric z');
Map.addLayer(asterIdxMosaic, {bands: ['alohRBD6','mgohRBD8','calciteCLI'], min: [1.0,1.0,1.0], max: [1.15,1.15,1.3]}, 'ASTER Al-OH/Mg-OH/CLI');

// ---------- 5. Export (60 m, UTM 43N) ----------
Export.image.toDrive({image: comp.toFloat(), description: 'gb_s2_composite_60m', region: aoi, scale: 60, crs: CRS, maxPixels: 1e10});
Export.image.toDrive({image: zstack.toFloat(), description: 'gb_s2_index_z_60m', region: aoi, scale: 60, crs: CRS, maxPixels: 1e10});
Export.image.toDrive({image: asterIdxMosaic.toFloat(), description: 'gb_aster_idx_60m', region: aoi, scale: 60, crs: CRS, maxPixels: 1e10});
