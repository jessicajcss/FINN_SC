"""make_tgz.py - turns the synthetic FINNv2.9.1 text files written by make_data.py into yearly .tgz archives, as found
on NCAR GDEX on 17 Nov 2026 (<year>_eachfire_modisviirs/FINNv2.9.1_modvrs_{MOZART,SAPRC,base_FRP}_<year>.tgz), to test
route T of FINN_2024_2025_NRT_vs_v291_colab.ipynb (version of 18 Nov 2026). 2024: one annual uncompressed member;
2025: twelve monthly gzip members in a subfolder; NMOC removed from the base_FRP members (tests the handling of absent
species); a MOZART archive (2024) and a SAPRC archive without text files (2025) test the choice of speciation.
Usage: python3 make_tgz.py T   (T: the folder given to make_data.py)"""
import gzip, io, sys, tarfile
from pathlib import Path
import pandas as pd

g = Path(sys.argv[1]) / 'www/gdex/d312009'


def drop_nmoc_text(p):
    with gzip.open(p, 'rt') as f:
        df = pd.read_csv(f, skipinitialspace=True, low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    return df.drop(columns=[c for c in df.columns if c == 'NMOC']).to_csv(index=False)


d24 = g / '2024_eachfire_modisviirs'
data = drop_nmoc_text(d24 / 'FINNv2.9.1_modvrs_GEOSCHEM_2024_c20261020.txt.gz').encode()
with tarfile.open(d24 / 'FINNv2.9.1_modvrs_base_FRP_2024.tgz', 'w:gz') as tf:
    ti = tarfile.TarInfo('FINNv2.9.1_modvrs_base_FRP_2024.txt'); ti.size = len(data); tf.addfile(ti, io.BytesIO(data))
with tarfile.open(d24 / 'FINNv2.9.1_modvrs_MOZART_2024.tgz', 'w:gz') as tf:
    tf.add(d24 / 'FINNv2.9.1_modvrs_MOZART_2024_c20261020.txt.gz', arcname='out/FINNv2.9.1_modvrs_MOZART_2024.txt.gz')
for p in d24.glob('*.txt.gz'):
    p.unlink()
d25 = g / '2025_eachfire_modisviirs'
with tarfile.open(d25 / 'FINNv2.9.1_modvrs_base_FRP_2025.tgz', 'w:gz') as tf:
    for p in sorted(d25.glob('FINNv2.9.1_modvrs_GEOSCHEM_2025*.txt.gz')):
        mm = p.name.split('_')[3][4:6]
        data = gzip.compress(drop_nmoc_text(p).encode())
        ti = tarfile.TarInfo(f'2025/FINNv2.9.1_modvrs_base_FRP_2025{mm}.txt.gz'); ti.size = len(data); tf.addfile(ti, io.BytesIO(data))
with tarfile.open(d25 / 'FINNv2.9.1_modvrs_SAPRC_2025.tgz', 'w:gz') as tf:
    data = b'DAY,POLYID\n'; ti = tarfile.TarInfo('readme.pdf'); ti.size = len(data); tf.addfile(ti, io.BytesIO(data))
for p in d25.glob('*.txt.gz'):
    p.unlink()
for d in (d24, d25):
    print(d.name, sorted(x.name for x in d.iterdir()))
