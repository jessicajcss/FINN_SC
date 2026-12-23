"""Synthetic ADS client for the offline test of GFAS_SC_2012_2025.ipynb.

Writes global 0.1 deg netCDF files shaped like the ADS GFAS output as documented (lat 89.95..-89.95, lon 0.05..359.95,
valid_time stamped at the end of the UTC day, i.e. day + 1, short names, kg m**-2 s**-1). Values: FACTOR x the FINN
MODIS+VIIRS records of the same day summed on each 0.1 deg cell (FINN DAY taken as the UTC day), so the notebook
must return FINN/GFAS = 1/FACTOR on interior cells. More than two variables -> zip with one file per variable
(the ADS netCDF conversion may split a request). GFAS_FAKE_COST_LIMIT=1 -> refuses multi-variable requests.
"""
import os, zipfile, datetime as dt
import numpy as np, pandas as pd, netCDF4

FACTOR = 0.5
R = 6371000.0
SHORT = {"wildfire_flux_of_carbon_dioxide": ("co2fire", "CO2"),
         "wildfire_flux_of_carbon_monoxide": ("cofire", "CO"),
         "wildfire_flux_of_particulate_matter_d_2_5_µm": ("pm2p5fire", "PM25"),
         "wildfire_combustion_rate": ("crfire", "DM"),
         "wildfire_flux_of_organic_carbon": ("ocfire", "OC"),
         "wildfire_flux_of_black_carbon": ("bcfire", "BC"),
         "wildfire_overall_flux_of_burnt_carbon": ("cfire", None),
         "wildfire_radiative_power": ("frpfire", None),
         "wildfire_fraction_of_area_observed": ("offire", None)}
LAT = np.round(np.arange(89.95, -90.0, -0.1), 2)
LON = np.round(np.arange(0.05, 360.0, 0.1), 2)


def _finn():
    p = os.environ["GFAS_FAKE_FINN"]
    d = pd.read_csv(p, usecols=["year", "sensor", "DAY", "LONGI", "LATI", "AREA", "BMASS", "CO2", "CO", "PM25", "OC", "BC"])
    d = d[d.sensor == "MODIS+VIIRS"].copy()
    d["DM"] = d.AREA * d.BMASS / 1000.0
    d["date"] = pd.to_datetime(d.year.astype(str) + "-01-01") + pd.to_timedelta(d.DAY - 1, unit="D")
    # cell of each point: [edge, edge + 0.1) in integer thousandths of a degree (coordinates are given to 0.001)
    lat_cell = np.floor(np.rint(d.LATI * 1000) / 100).astype(int)            # southern edge in tenths
    lon_cell = np.floor(np.rint(d.LONGI * 1000) / 100).astype(int)
    d["j"] = 899 - lat_cell                                                   # row of LAT (89.95 = row 0)
    d["i"] = np.mod(lon_cell, 3600)                                           # column of LON (0.05 = column 0)
    return d


class FakeClient:
    def __init__(self):
        self.d = _finn()
        self.calls = []

    def _area(self, j):
        lat = LAT[j]
        return R ** 2 * np.radians(0.1) * np.abs(np.sin(np.radians(lat + 0.05)) - np.sin(np.radians(lat - 0.05)))

    def _write(self, path, variables, days):
        nc = netCDF4.Dataset(path, "w", format="NETCDF4")
        nc.createDimension("valid_time", len(days)); nc.createDimension("latitude", len(LAT)); nc.createDimension("longitude", len(LON))
        t = nc.createVariable("valid_time", "i8", ("valid_time",))
        t.units = "seconds since 1970-01-01"; t.calendar = "proleptic_gregorian"
        stamps = [(pd.Timestamp(x) + pd.Timedelta(days=1)) for x in days]      # end of the UTC day
        t[:] = [int(s.timestamp()) for s in stamps]
        la = nc.createVariable("latitude", "f8", ("latitude",)); la[:] = LAT; la.units = "degrees_north"
        lo = nc.createVariable("longitude", "f8", ("longitude",)); lo[:] = LON; lo.units = "degrees_east"
        for v in variables:
            short, col = SHORT[v]
            var = nc.createVariable(short, "f4", ("valid_time", "latitude", "longitude"), zlib=True, complevel=1,
                                    chunksizes=(1, len(LAT), len(LON)))
            var.units = "W m**-2" if short == "frpfire" else ("~" if short == "offire" else "kg m**-2 s**-1")
            var.long_name = v.replace("_", " ")
            for k, day in enumerate(days):
                f = np.zeros((len(LAT), len(LON)), "f4")
                if col is not None:
                    s = self.d[self.d.date == pd.Timestamp(day)].groupby(["j", "i"])[col].sum()
                    if len(s):
                        jj = s.index.get_level_values(0).values; ii = s.index.get_level_values(1).values
                        f[jj, ii] = FACTOR * s.values * 1000.0 / (self._area(jj) * 86400.0)   # t -> kg m-2 s-1
                var[k] = f
        nc.close()

    def retrieve(self, name, request, target):
        assert name == "cams-global-fire-emissions-gfas"
        assert request["temporal_aggregation"] == ["daily"] and request["data_format"] == "netcdf"
        variables = request["variable"]
        d0, d1 = request["date"][0].split("/")
        days = pd.date_range(d0, d1, freq="D")
        self.calls.append((tuple(variables), d0, d1))
        if os.environ.get("GFAS_FAKE_COST_LIMIT") and len(variables) > 1:
            raise Exception("400 Client Error: cost limits exceeded")
        if len(variables) > 2:
            zp = zipfile.ZipFile(target, "w")
            for v in variables:
                tmp = target + "_" + SHORT[v][0] + ".nc"
                self._write(tmp, [v], days)
                zp.write(tmp, os.path.basename(tmp)); os.remove(tmp)
            zp.close()
        else:
            self._write(target, variables, days)
        return target
