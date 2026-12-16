#!/usr/bin/env python3
"""Bygger typsnittet "Inter DS27" ur Inter 4.1 (SIL OFL, github.com/rsms/inter).

DS27 säger Aptos. Aptos får inte läggas ut på webben, så simuleringarna har
Aptos först i typsnittslistan och Inter som reserv (DS27-förslagets bilder är
renderade med Inter). Här byts lilla l mot Inters variant med svans (cv05),
så att Cl och Al inte kan läsas som CI och AI – även i canvas, där CSS-
inställningar inte når. Sedan skärs teckenuppsättningen ner till det
simuleringarna använder.

    pip install fonttools brotli
    python3 bygg_typsnitt.py Inter-Regular.woff2 Inter-DS27-400.woff2
    python3 bygg_typsnitt.py Inter-Bold.woff2 Inter-DS27-700.woff2
"""
import sys
from fontTools.ttLib import TTFont
from fontTools import subset

def cv05_map(f):
    gsub = f['GSUB'].table
    m = {}
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag == 'cv05':
            for li in fr.Feature.LookupListIndex:
                lk = gsub.LookupList.Lookup[li]
                for st in lk.SubTable:
                    if hasattr(st, 'ExtSubTable'): st = st.ExtSubTable
                    if hasattr(st, 'mapping'): m.update(st.mapping)
    return m

src, ut = sys.argv[1], sys.argv[2]  # t.ex. Inter-Regular.woff2 ur Inter 4.1 (github.com/rsms/inter)
f = TTFont(src)
m = cv05_map(f)
print('cv05:', m)
for t in f['cmap'].tables:
    for cp, g in list(t.cmap.items()):
        if g in m: t.cmap[cp] = m[g]
opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['*']; opts.name_IDs = ['*']; opts.notdef_outline = True
uni = list(range(0x20,0x7f)) + list(range(0xa0,0x180)) + list(range(0x2000,0x20a0)) + list(range(0x2190,0x2200)) + [0x2212,0x2261,0x2260,0x2264,0x2265,0x2713,0x2717,0x394,0x3bc,0x2022,0x2026,0x25cf]
s = subset.Subsetter(opts); s.populate(unicodes=uni); s.subset(f)
f.flavor = 'woff2'; f.save(ut)
import os; print(ut, os.path.getsize(ut))
