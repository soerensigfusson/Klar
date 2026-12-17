#!/usr/bin/env python3
"""Bygger Klars indbyggede ordbog ud fra Stavekontrolden (Hunspell).

Kun til udvikling. Brug:

    python tools/byg_ordbog.py [MAPPE_MED_index.aff_OG_index.dic]

Uden mappe hentes ordbogen fra github.com/wooorm/dictionaries (dictionaries/da).
Scriptet skriver ORDBOG3, ORDBOG4 og ANAGRAM_EKSTRA ind i index.html mellem
markørerne /*ORDBOG-START*/ og /*ORDBOG-SLUT*/.

Ordbog: Stavekontrolden © Foreningen for frit tilgængelige sprogværktøjer,
licens GPL-2.0 / LGPL-2.1 / MPL-1.1. Se ORDBOG-LICENS.md.
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

ROD = pathlib.Path(__file__).resolve().parent.parent
INDEX = ROD / "index.html"
BOGSTAVER = re.compile(r"[a-zæøå]+")
VOKALER = set("aeiouyæøå")

# Hunspell-flag i Stavekontrolden (se index.aff)
ULOVLIG, KRAEVER_AFFIKS, KUN_SAMMENSAT = "6", "8", "36"
PROPRIUM = {"9", "54"}
APOSTROF = {"50", "51", "75", "76"}
BINDESTREG = "37"

# Forkortelser og lignende, som ordbogen ikke selv mærker (opgave 2).
UDELUK = set("""
atm avs aspx cad cal cif com cos cot etb exp kcal mbar mmol mso nmol vuc vvu
fre lør ons tir tirs tors
iii vii viii xii xiii xiv xix xvi xvii xxi xxii xxiv xxix xxvi
""".split())


def hent_kilde():
    mappe = pathlib.Path(tempfile.mkdtemp(prefix="stavekontrolden-"))
    subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
                    "https://github.com/wooorm/dictionaries", str(mappe)], check=True)
    subprocess.run(["git", "-C", str(mappe), "sparse-checkout", "set", "dictionaries/da"], check=True)
    return mappe / "dictionaries" / "da"


def laes_regler(aff):
    regler = {}
    linjer = aff.splitlines()
    i = 0
    while i < len(linjer):
        p = linjer[i].split()
        if p and p[0] in ("PFX", "SFX") and len(p) == 4 and p[3].isdigit():
            typ, flag, kryds, n = p[0], p[1], p[2] == "Y", int(p[3])
            liste = []
            for j in range(1, n + 1):
                q = linjer[i + j].split()
                fjern = "" if q[2] == "0" else q[2]
                tilf, _, fortsat = q[3].partition("/")
                tilf = "" if tilf == "0" else tilf
                betingelse = q[4] if len(q) > 4 else "."
                rx = re.compile(("^" + betingelse) if typ == "PFX" else (betingelse + "$"))
                liste.append((fjern, tilf, fortsat.split(",") if fortsat else [], rx))
            regler[flag] = (typ, kryds, liste)
            i += n + 1
        else:
            i += 1
    return regler


def anvend(regler, ord_, flag):
    typ, kryds, liste = regler[flag]
    for fjern, tilf, fortsat, rx in liste:
        if not rx.search(ord_):
            continue
        if typ == "SFX":
            if fjern and not ord_.endswith(fjern):
                continue
            yield ord_[: len(ord_) - len(fjern)] + tilf, fortsat, typ, kryds
        else:
            if fjern and not ord_.startswith(fjern):
                continue
            yield tilf + ord_[len(fjern):], fortsat, typ, kryds


def boej(regler, ord_, flag):
    spaerret = {KRAEVER_AFFIKS, KUN_SAMMENSAT, ULOVLIG}
    former = set()
    if not spaerret & set(flag):
        former.add(ord_)
    for f in flag:
        if f not in regler:
            continue
        for o2, fortsat, typ, kryds in anvend(regler, ord_, f):
            if KUN_SAMMENSAT in fortsat or ULOVLIG in fortsat:
                continue
            if KRAEVER_AFFIKS not in fortsat:
                former.add(o2)
            for f2 in fortsat:
                if f2 in regler and f2 not in spaerret:
                    for o3, f3, _, _ in anvend(regler, o2, f2):
                        if not spaerret & set(f3):
                            former.add(o3)
            if typ == "SFX" and kryds:
                for pf in flag:
                    if pf in regler and regler[pf][0] == "PFX" and regler[pf][1]:
                        for o4, _, _, _ in anvend(regler, o2, pf):
                            former.add(o4)
    return former


def alle_former(mappe):
    regler = laes_regler((mappe / "index.aff").read_text(encoding="utf-8"))
    ud = set()
    for linje in (mappe / "index.dic").read_text(encoding="utf-8").splitlines()[1:]:
        tokens = linje.split()
        if not tokens or tokens[0].startswith("#"):
            continue
        ord_, _, flagtekst = tokens[0].partition("/")
        flag = [x for x in flagtekst.split(",") if x]
        if not BOGSTAVER.fullmatch(ord_):            # egennavne (stort bogstav), tegn
            continue
        if PROPRIUM & set(flag) or APOSTROF & set(flag) or flag == [BINDESTREG]:
            continue
        former = boej(regler, ord_, flag)
        former |= {t[3:] for t in tokens[1:] if t.startswith("al:")}
        for f in former:
            if BOGSTAVER.fullmatch(f) and VOKALER & set(f) and f not in UDELUK:
                ud.add(f)
    return ud


def opgaveord(html):
    """Ordene, Anagram kan stille (ORD, ORD_BARN og ORD_MELLEM i index.html)."""
    ord_ = set()
    for navn in ("ORD", "ORD_BARN", "ORD_MELLEM"):
        blok = re.search(r"var " + navn + r"=\{(.*?)\};", html, re.S).group(1)
        for liste in re.findall(r":'([^']*)'", blok):
            ord_ |= set(liste.split())
    return ord_


def main():
    mappe = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else hent_kilde()
    former = alle_former(mappe)
    html = INDEX.read_text(encoding="utf-8")
    o3 = sorted(w.upper() for w in former if len(w) == 3)
    o4 = sorted(w.upper() for w in former if len(w) == 4)
    noegler = {}
    for w in former:
        noegler.setdefault("".join(sorted(w.upper())), []).append(w.upper())
    ekstra = {}
    for w in sorted(opgaveord(html)):
        alt = sorted(x for x in noegler.get("".join(sorted(w)), []) if x != w)
        if alt:
            ekstra[w] = alt
    blok = ("/*ORDBOG-START*/\n"
            "// Genereret af tools/byg_ordbog.py ud fra Stavekontrolden (se ORDBOG-LICENS.md). Ret ikke i hånden.\n"
            "var ORDBOG3='%s'.split(' ');\n"
            "var ORDBOG4='%s'.split(' ');\n"
            "var ANAGRAM_EKSTRA=%s;\n"
            "/*ORDBOG-SLUT*/") % (" ".join(o3), " ".join(o4), json.dumps(ekstra, ensure_ascii=False, separators=(",", ":")))
    ny = re.sub(r"/\*ORDBOG-START\*/.*?/\*ORDBOG-SLUT\*/", lambda m: blok, html, count=1, flags=re.S)
    if ny == html and "/*ORDBOG-START*/" not in html:
        sys.exit("Markørerne /*ORDBOG-START*/ og /*ORDBOG-SLUT*/ mangler i index.html")
    INDEX.write_text(ny, encoding="utf-8")
    print(f"ORDBOG3: {len(o3)} ord, ORDBOG4: {len(o4)} ord, anagram-alternativer: {len(ekstra)} opgaveord, "
          f"blok: {len(blok.encode('utf-8')) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
