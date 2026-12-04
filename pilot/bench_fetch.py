"""Harder benchmark, step 1 (data only, no AI calls): records for about 350 compounds from three databases.

Per compound and database, up to 8 entries (polymorphs), lowest energy above hull first, with formation energy per atom,
energy above hull, band gap and space group:
  - Materials Project: its API (key MP_API_KEY), which gives band gaps too
  - JARVIS-DFT and Alexandria: their OPTIMADE endpoints
Also checks a list of made-up but plausible compounds (real elements, unusual ratios) and keeps those absent from all three.
Writes bench_data.json. Resumable: compounds already in the file are skipped.
"""
import json, os, sys, time, urllib.request, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import build_data_lib as L
OUT = os.path.join(H, "bench_data.json"); KEY = os.environ.get("MP_API_KEY", "")

FAMILIES = {
 "oxides": "Li2O Na2O K2O Rb2O Cs2O BeO MgO CaO SrO BaO Sc2O3 Y2O3 La2O3 CeO2 Pr2O3 Nd2O3 Sm2O3 Gd2O3 Er2O3 Yb2O3 Lu2O3 TiO2 Ti2O3 TiO ZrO2 HfO2 "
           "VO2 V2O3 V2O5 NbO NbO2 Nb2O5 Ta2O5 CrO2 Cr2O3 CrO3 MoO2 MoO3 WO2 WO3 MnO MnO2 Mn2O3 Mn3O4 ReO3 FeO Fe2O3 Fe3O4 CoO Co3O4 NiO CuO Cu2O "
           "Ag2O ZnO CdO HgO B2O3 Al2O3 Ga2O3 In2O3 Tl2O3 SiO2 GeO2 SnO SnO2 PbO PbO2 Sb2O3 Bi2O3 TeO2 SeO2 RuO2 IrO2 OsO2 PdO PtO2 ThO2 UO2",
 "perovskites_and_ternary_oxides": "SrTiO3 BaTiO3 CaTiO3 PbTiO3 KNbO3 NaNbO3 LiNbO3 LiTaO3 KTaO3 BaZrO3 SrZrO3 CaZrO3 LaAlO3 LaGaO3 LaFeO3 LaMnO3 "
           "LaCoO3 LaNiO3 LaCrO3 YAlO3 SrSnO3 BaSnO3 SrHfO3 BaHfO3 MgAl2O4 ZnAl2O4 CoAl2O4 NiFe2O4 CoFe2O4 ZnFe2O4 MnFe2O4 MgFe2O4 Li4Ti5O12 "
           "LiCoO2 LiNiO2 LiMnO2 LiMn2O4 LiFePO4 LiMnPO4 LiCoPO4 NaCoO2 Mg2SiO4 Zn2SiO4 CaSiO3 MgSiO3 Al2SiO5 ZrSiO4 Y3Al5O12 BiFeO3 SrRuO3 CaMnO3",
 "nitrides": "Li3N Be3N2 Mg3N2 Ca3N2 BN AlN GaN InN Si3N4 Ge3N4 TiN ZrN HfN VN NbN TaN CrN Mo2N W2N ScN YN LaN Zn3N2 Cu3N Fe4N",
 "carbides_borides_silicides": "B4C SiC TiC ZrC HfC VC NbC TaC Cr3C2 Mo2C WC W2C Fe3C Al4C3 Be2C CaC2 MgB2 AlB2 TiB2 ZrB2 HfB2 NbB2 TaB2 CrB2 "
           "LaB6 CaB6 CeB6 FeB Fe2B CoB NiB MoB WB CoSi2 NiSi2 TiSi2 MoSi2 WSi2 CrSi2 FeSi FeSi2 Mg2Si CaSi2 TaSi2 NbSi2 ZrSi2 VSi2 Ni2Si",
 "chalcogenides": "ZnS ZnSe ZnTe CdS CdSe CdTe HgS HgSe HgTe PbS PbSe PbTe SnS SnSe SnTe GeS GeSe GeTe MoS2 MoSe2 MoTe2 WS2 WSe2 WTe2 "
           "TiS2 TiSe2 ZrS2 ZrSe2 HfS2 NbS2 NbSe2 TaS2 TaSe2 SnS2 SnSe2 PtS2 PdS FeS FeS2 CoS2 NiS NiS2 CuS Cu2S Cu2Se Ag2S Ag2Se In2S3 "
           "In2Se3 Ga2S3 Ga2Se3 GaS GaSe InSe Bi2S3 Bi2Se3 Bi2Te3 Sb2S3 Sb2Se3 Sb2Te3 As2S3 MnS MnSe Cr2S3 La2S3 CuInS2 CuInSe2 CuGaS2 "
           "CuGaSe2 AgInS2 Cu2ZnSnS4 ZnIn2S4 Li2S Na2S K2S MgS CaS SrS BaS",
 "pnictides": "AlP AlAs AlSb GaP GaAs GaSb InP InAs InSb BP BAs Zn3P2 Cd3As2 Cd3P2 Mg3Sb2 Mg3Bi2 ZnSb CoSb3 NiP2 FeP FeP2 CoP NiP Ni2P "
           "Cu3P MoP WP TaAs NbAs NbP TaP MnAs MnSb CrAs ScN YSb LaSb Li3P Na3Sb K3Sb Ca3P2",
 "halides": "LiF LiCl LiBr LiI NaF NaCl NaBr NaI KF KCl KBr KI RbF RbCl RbBr RbI CsF CsCl CsBr CsI MgF2 MgCl2 CaF2 CaCl2 SrF2 SrCl2 BaF2 "
           "BaCl2 AlF3 AlCl3 ScF3 YF3 LaF3 CeF3 ZnF2 ZnCl2 CdF2 CdCl2 PbF2 PbCl2 PbI2 SnI2 BiI3 CuCl CuBr CuI AgF AgCl AgBr AgI TlCl TlBr "
           "MnF2 FeF2 FeF3 CoF2 NiF2 CrCl3 FeCl2 FeCl3 NiCl2 CoCl2 TiCl3 VCl3 CsPbI3 CsPbBr3 CsPbCl3 CsSnI3 KMgF3 KNiF3 NaMgF3 Cs2AgBiBr6",
 "intermetallics_and_elements": "Si Ge C Sn B NiAl FeAl CoAl TiAl Ti3Al Ni3Al Fe3Al CuZn Cu3Au CuAu Ni3Fe FeCo FePt CoPt NiTi TiNi3 Nb3Sn "
           "Nb3Al V3Si Mg2Ge Mg2Sn MgZn2 MgCu2 MgNi2 LaNi5 SmCo5 Al3Ti Al3Zr Al3Sc NiGa CoGa FeGa3 Mn3Sn Mn3Ge Fe2P Ni3Sn Cu6Sn5 Cu3Sn "
           "Ag3Sn AuAl2 PtAl2 RuAl TiFe ZrCo ZrNi HfNi NbCo3 Co2MnSi Ni2MnGa Cu2MnAl Fe2VAl TiNiSn ZrNiSn HfNiSn TiCoSb ZrCoSb NbFeSb",
 "hydrides_and_other": "LiH NaH KH MgH2 CaH2 TiH2 ZrH2 YH2 LaH2 AlH3 LiBH4 NaBH4 LiAlH4 Li3PO4 Ca3(PO4)2_skip AlPO4 BPO4 LiBO2 Li2CO3 CaCO3 "
           "MgCO3 SrCO3 BaCO3 Na2CO3 K2CO3 Li2SO4 CaSO4 BaSO4 SrSO4 MgSO4 Na2SO4 K2SO4",
}
REAL = [f for fam in FAMILIES.values() for f in fam.split() if not f.endswith("_skip")]
REAL = list(dict.fromkeys(REAL))
FAKE_CANDIDATES = ("Ga5N7 Ti7O2 Zn4S7 Mg5O8 Al7N3 Cu5Se8 Fe7S2 Ni5P8 Co7Sb2 Li5Br3 Na7Cl4 K5I8 Ca7F3 Sr5S9 Ba7O3 Sc5N8 Y7C2 Zr5S9 Hf7N3 V5Se7 "
                   "Nb7O9 Ta5S8 Cr7Te2 Mo5Se9 W7S3 Mn5Te8 Ru7O3 Rh5S8 Pd7Se2 Ag5Te8 Cd7S2 In5O8 Sn7S2 Sb5O9 Bi7S2 Ge5N8 Si7C2 B7N3 Al5P8 "
                   "Ga7As2 Zn5Te9 Mg7Si3 La5N8 Ce7S2 Gd5O8 Er7N3 Yb5S9 Th7O2 U5N9 Ti5Se9 Fe5Sb8 Co5Te9 Cu7S9 Ni7Se2").split()

def mp(formula):
    q = urllib.parse.urlencode({"formula": formula, "_fields": "material_id,formation_energy_per_atom,energy_above_hull,band_gap,symmetry,deprecated",
                                "_limit": 100})
    req = urllib.request.Request("https://api.materialsproject.org/materials/summary/?" + q, headers={"X-API-KEY": KEY, "user-agent": "materials-trust-pilot/0.1"})
    for t in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as f: d = json.load(f).get("data", [])
            break
        except Exception as e:
            err = e; time.sleep(5 * (t + 1))
    else: raise err
    out = [{"id": r["material_id"], "ef": L.num(r.get("formation_energy_per_atom")), "hull": L.num(r.get("energy_above_hull")),
            "gap": L.num(r.get("band_gap")), "method": "MP default (GGA/GGA+U/r2SCAN mix)", "spg": (r.get("symmetry") or {}).get("symbol")}
           for r in d if not r.get("deprecated")]
    return sorted([o for o in out if o["hull"] is not None and o["ef"] is not None], key=lambda o: o["hull"])

def entries(db, formula):
    if db == "mp": return mp(formula)
    return [o for o in L.fetch(db, L.optimade_formula(formula)) if o["ef"] is not None]

data = json.load(open(OUT)) if os.path.exists(OUT) else {"real": {}, "fake": {}}
assert KEY, "MP_API_KEY is missing"
for f in REAL:
    if f in data["real"]: continue
    rec = {}
    for db in ("mp", "jarvis", "alexandria"):
        try: rs = entries(db, f); rec[db] = {"n_entries": len(rs), "entries": rs[:8]}
        except Exception as e: rec[db] = {"error": str(e)[:150]}
    data["real"][f] = rec
    print(f, {db: (v.get("n_entries") if "n_entries" in v else "ERR") for db, v in rec.items()}, flush=True)
    if len(data["real"]) % 20 == 0: json.dump(data, open(OUT, "w"), indent=0)
for f in FAKE_CANDIDATES:
    if f in data["fake"]: continue
    found = {}
    for db in ("mp", "jarvis", "alexandria"):
        try: found[db] = len(entries(db, f))
        except Exception as e: found[db] = "error"
    data["fake"][f] = found; print("fake?", f, found, flush=True)
json.dump(data, open(OUT, "w"), indent=0)
full = [f for f, r in data["real"].items() if all(r.get(db, {}).get("n_entries") for db in ("mp", "jarvis", "alexandria"))]
fakes = [f for f, r in data["fake"].items() if all(v == 0 for v in r.values())]
print(f"compounds asked: {len(REAL)}; with data in all three databases: {len(full)}; usable fakes (absent everywhere): {len(fakes)}")
