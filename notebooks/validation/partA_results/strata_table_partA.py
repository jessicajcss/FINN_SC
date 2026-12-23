"""Population of the FINN sample (records and FINN area by land-cover group and year): outputs/agreement/finn_population_by_stratum.csv"""
from _common import HERE, setup
G = setup(HERE / "outputs" / "agreement")
RA, REC = G["RA"], G["REC"]
T = RA.groupby(["lc", "year"]).agg(records=("AREA", "size"), finn_km2=("AREA", lambda a: a.sum() / 1e6),
                                   versions=("version", lambda v: "/".join(sorted(set(v)))))
T.to_csv(HERE / "outputs" / "agreement" / "finn_population_by_stratum.csv")
Y = REC[REC.year.isin(G["YEARS_A"])]
print(T.round(1).to_string()); print("records", int(T.records.sum()), "| FINN km2", round(T.finn_km2.sum(), 1),
      "| all records 2019-2023 km2", round(Y.AREA.sum() / 1e6, 1), "| share in frame %", round(100 * RA.AREA.sum() / Y.AREA.sum(), 2))
