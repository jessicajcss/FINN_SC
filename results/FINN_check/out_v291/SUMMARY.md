# FINN 2024-2025: NRT v2.5.1 against FINNv2.9.1 (final detections), Santa Catarina

Run of 2026-11-17 23:19 (Colab). Files: gdex_catalog.csv, v291_file_stats.csv.

- NRT 2024: ID convention FIREID=detection (single coordinate per FIREID 100.0%, per POLYID 94.802%)
- NRT 2025: ID convention FIREID=detection (single coordinate per FIREID 100.0%, per POLYID 94.826%)
- Days without an NRT file: 42 (2024: 40, 2025: 2)
- Route T skipped: no FINNv2.9.1 text (each fire) file for 2024-2025 was found. Sections 6-13 and 15 do not run; the emissions are compared with the gridded files (section 14). For detections, events, area and municipalities, save the GDEX download list of the text files in /content/drive/MyDrive/FINN_check.
- Route G: netCDF files to read: 32 | 2012: CO2 (v2.5), 2013: CO2 (v2.5), 2014: CO2 (v2.5), 2015: CO2 (v2.5), 2016: CO2 (v2.5), 2017: CO2 (v2.5), 2018: CO2 (v2.5), 2019: CO2 (v2.5), 2020: CO2 (v2.5), 2021: CO2 (v2.5), 2022: CO2 (v2.5), 2023: CO2 (v2.5), 2024: BC/CH4/CO/CO2/NH3/NO/NO2/OC/PM25/SO2 (v2.9.1), 2025: BC/CH4/CO/CO2/NH3/NO/NO2/OC/PM25/SO2 (v2.9.1)
- Years <= 2023 with v2.9.1 text files: [] | overlap year(s) for section 12: []
- final v2.5.1 2024: ID convention FIREID=detection (single coordinate per FIREID 100.0%, per POLYID 93.398%)
- Grid 0.100 x 0.100 deg, 1799 x 3600 cells; SC box 38 x 59; 753 cells entirely inside SC, 253 on the border; area inside SC from the cell fractions 95,891 km2 (IBGE: about 95,700 km2)
- WARNING FINNv2.9.1_modvrs_BC_0.1x0.1_20240101_20241231.nc: units 'molecules/cm^2/s' without a molecular weight for BC; not used
- WARNING FINNv2.9.1_modvrs_OC_0.1x0.1_20240101_20241231.nc: units 'molecules/cm^2/s' without a molecular weight for OC; not used
- WARNING FINNv2.9.1_modvrs_PM25_0.1x0.1_20240101_20241231.nc: units 'molecules/cm^2/s' without a molecular weight for PM25; not used
- WARNING FINNv2.9.1_modvrs_BC_0.1x0.1_20250101_20251231.nc: units 'molecules/cm^2/s' without a molecular weight for BC; not used
- WARNING FINNv2.9.1_modvrs_OC_0.1x0.1_20250101_20251231.nc: units 'molecules/cm^2/s' without a molecular weight for OC; not used
- WARNING FINNv2.9.1_modvrs_PM25_0.1x0.1_20250101_20251231.nc: units 'molecules/cm^2/s' without a molecular weight for PM25; not used
- Route G units, v2.5: CO2: 'molecules/cm^2/s': molecules (molar mass table), per cm2, rate x seconds of the step x 1
- Route G units, v2.9.1: BC: units 'molecules/cm^2/s' without a molecular weight for BC; CH4: 'molecules/cm^2/s': molecules (molar mass table), per cm2, rate x seconds of the step x 1; CO2: 'molecules/cm^2/s': molecules (molar mass table), per cm2, rate x seconds of the step x 1; CO: 'molecules/cm^2/s': molecules (molar mass table), per cm2, rate x seconds of the step x 1; NH3: 'molecules/cm^2/s': molecules (molar mass table), per cm2, rate x seconds of the step x 1; NO2: 'molecules/cm^2/s': molecules (molar mass table), per cm2, rate x seconds of the step x 1; NO: 'molecules/cm^2/s': molecules (molar mass table), per cm2, rate x seconds of the step x 1; OC: units 'molecules/cm^2/s' without a molecular weight for OC; PM25: units 'molecules/cm^2/s' without a molecular weight for PM25; SO2: 'molecules/cm^2/s': molecules (molar mass table), per cm2, rate x seconds of the step x 1
- Route G check CO2, 2012-2023 (gridded v2.5 files against the FINN_SC records): interior cells ratio 1.000-1.003; State from the cell fractions over FINN_SC point in polygon 0.995-1.014; interior cells hold 87.7-92.0% of the FINN_SC CO2
- Route G 2024 (v2.9.1): 366 daily steps of 366 days; days with zero CO2 worldwide: 0 []
- Route G 2024: on the 40 days without an NRT file, v2.9.1 has CO2 in the interior cells of SC on 17 days (477.0 kt)
- Route G 2025 (v2.9.1): 365 daily steps of 365 days; days with zero CO2 worldwide: 0 []
- Route G 2025: on the 2 days without an NRT file, v2.9.1 has CO2 in the interior cells of SC on 2 days (24.7 kt)
- Route G 2024 CO2, interior cells (90.2% of the NRT SC CO2): v2.9.1/NRT = 0.813 on the days with an NRT file and 0.957 on all days; 15.0% of the v2.9.1 CO2 fell on the days without an NRT file (estimate from the other years: median 20.92%, IQR 12.11-23.82%)
- Route G 2024 CO2, State: v2.9.1 3.542 Mt (cells weighted by their area in SC; see the check above for its accuracy) against NRT 3.677 Mt (texts v8)
- Route G 2025 CO2, interior cells (90.9% of the NRT SC CO2): v2.9.1/NRT = 0.834 on the days with an NRT file and 0.842 on all days; 0.9% of the v2.9.1 CO2 fell on the days without an NRT file
- Route G 2025 CO2, State: v2.9.1 2.992 Mt (cells weighted by their area in SC; see the check above for its accuracy) against NRT 3.555 Mt (texts v8)
- Route G Jan-Apr 2024 CO2 (interior cells, days with an NRT file): final v2.5.1/NRT = 0.864 (detections, same code); v2.9.1/final v2.5.1 = 0.844 (code, final detections); v2.9.1/NRT = 0.730
- Route G CO2 2023->2024: final gridded files +8.0% (interior cells) and +6.2% (State, cell fractions); texts v8 +13.2% (interior cells) and +10.6% (State)
- Route G CO2 2024->2025: final gridded files -14.2% (interior cells) and -15.5% (State, cell fractions); texts v8 -2.6% (interior cells) and -3.3% (State)
