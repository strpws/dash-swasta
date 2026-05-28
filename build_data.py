"""Clean the BAN-PT accreditation xlsx into a compact JSON and inject it into index.html.

Re-runnable: replaces the content between the dataset <script> markers in index.html.
Also writes dataset.json for inspection.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

SRC = "data dashboard swasta.xlsx"
SHEET = "d4 s1 only no PTKL"
HTML = "index.html"
JSON_OUT = "dataset.json"

# Map every raw `peringkat` spelling to a canonical display label.
RANK_CANON = {
    "unggul": "Unggul",
    "a": "A",
    "terakreditasi unggul": "Terakreditasi Unggul",
    "baik sekali": "Baik Sekali",
    "b": "B",
    "baik": "Baik",
    "c": "C",
    "terakreditasi": "Terakreditasi",
    "terakreditasi pertama": "Terakreditasi Pertama",
    "terakreditasi sementara": "Terakreditasi Sementara",
    "tidak terakreditasi": "Tidak Terakreditasi",
}


def canon_rank(raw: str) -> str:
    key = " ".join(str(raw).strip().lower().split())
    return RANK_CANON.get(key, str(raw).strip())


# Indonesian title-casing for ALL-CAPS program names. Names that already contain
# lowercase letters are left untouched (only the caps issue is fixed, wording is kept).
TC_SMALL = {"dan", "di", "ke", "dari", "yang", "untuk", "dengan", "atau",
            "pada", "dalam", "serta", "bagi", "tanpa"}
TC_ACRO = {"PGMI", "PGRA", "PGSD", "PJJ", "PAI", "PGPAUD", "TIK"}


def normalize_prodi(name: str) -> str:
    name = " ".join(str(name).strip().split())
    if re.search("[a-z]", name):  # already mixed-case → keep as-is
        return name
    tokens = re.findall(r"[A-Za-z]+|[^A-Za-z]+", name)
    out, widx = [], 0
    for tok in tokens:
        if tok[:1].isalpha():
            up = tok.upper()
            if up in TC_ACRO:
                out.append(up)
            elif widx > 0 and tok.lower() in TC_SMALL:
                out.append(tok.lower())
            else:
                out.append(tok.capitalize())
            widx += 1
        else:
            out.append(tok)
    return "".join(out)


def tier_of(akre_fix: str) -> int:
    # peringkat_akre_fix begins with the tier digit, e.g. "1. A dan Unggul"
    s = str(akre_fix).strip()
    return int(s[0]) if s and s[0].isdigit() else 0


def iso_date(v):
    if pd.isna(v):
        return None
    if isinstance(v, str):
        s = v.strip()
        # already ISO-ish
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
        if m:
            return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
        try:
            return pd.to_datetime(s).strftime("%Y-%m-%d")
        except Exception:
            return None
    try:
        return pd.Timestamp(v).strftime("%Y-%m-%d")
    except Exception:
        return None


def main():
    df = pd.read_excel(SRC, sheet_name=SHEET)

    # Fix ALL-CAPS program names (e.g. "ILMU KEPERAWATAN" -> "Ilmu Keperawatan").
    # Wording is preserved; only capitalization is normalized. Case-only variants
    # collapse together (e.g. "FARMASI" -> "Farmasi" merges with existing "Farmasi").
    df["program_studi"] = df["program_studi"].map(normalize_prodi)

    # Deduplicate: keep one record per (institution, program, jenjang) — the most
    # recent accreditation (latest year, then latest expiry). The source has 521
    # rows across 192 program slots that are repeated historical/duplicate SKs.
    df["__pt"] = df["perguruan_tinggi_fix"].astype(str).str.strip()
    df["__prodi"] = df["program_studi"].astype(str).str.strip()
    df["__st"] = df["strata_fix"].astype(str).str.strip().str.upper()
    df["__tahun"] = pd.to_numeric(df["tahun"], errors="coerce")
    df["__exp"] = pd.to_datetime(df["tanggal_kedaluarsa"], errors="coerce")
    before = len(df)
    df = (df.sort_values(["__tahun", "__exp"], ascending=False, na_position="last")
            .drop_duplicates(subset=["__pt", "__prodi", "__st"], keep="first")
            .reset_index(drop=True))
    print(f"deduplicated: {before} -> {len(df)} rows ({before - len(df)} removed)")

    # Dictionaries
    cities, city_idx = [], {}
    provs, prov_idx = [], {}
    progs, prog_idx = [], {}
    ranks, rank_idx = [], {}
    insts, inst_idx = [], {}

    def intern(name, store, idx):
        if name not in idx:
            idx[name] = len(store)
            store.append(name)
        return idx[name]

    # First pass: resolve each institution's location (mode of its rows).
    inst_cities = {}
    inst_provs = {}
    inst_wil = {}
    for _, r in df.iterrows():
        nm = str(r["perguruan_tinggi_fix"]).strip()
        inst_cities.setdefault(nm, Counter())[str(r["Kota Fix"]).strip()] += 1
        inst_provs.setdefault(nm, Counter())[str(r["Provinsi"]).strip()] += 1
        w = r["wilayah"]
        if pd.notna(w):
            inst_wil.setdefault(nm, Counter())[int(w)] += 1

    rows = []
    multi_loc = 0
    for _, r in df.iterrows():
        nm = str(r["perguruan_tinggi_fix"]).strip()
        if nm not in inst_idx:
            city = inst_cities[nm].most_common(1)[0][0]
            prov = inst_provs[nm].most_common(1)[0][0]
            wil = inst_wil[nm].most_common(1)[0][0] if nm in inst_wil else 0
            if len(inst_cities[nm]) > 1:
                multi_loc += 1
            ci = intern(city, cities, city_idx)
            pi = intern(prov, provs, prov_idx)
            inst_idx[nm] = len(insts)
            insts.append([nm, ci, pi, wil])
        ii = inst_idx[nm]

        gi = intern(str(r["program_studi"]).strip(), progs, prog_idx)
        strata = 1 if str(r["strata_fix"]).strip().upper() == "D4" else 0
        tier = tier_of(r["peringkat_akre_fix"])
        rk = canon_rank(r["peringkat"])
        ri = intern(rk, ranks, rank_idx)
        tahun = r["tahun"]
        tahun = int(tahun) if pd.notna(tahun) and tahun else None

        exp = iso_date(r["tanggal_kedaluarsa"])
        if exp is None:
            st = str(r["status_kedaluarsa"]).lower()
            exp = "EVAL" if "evaluasi" in st else None

        rows.append([ii, gi, strata, tier, ri, tahun, exp])

    data = {
        "cities": cities,
        "provs": provs,
        "progs": progs,
        "ranks": ranks,
        "insts": insts,   # [name, cityIdx, provIdx, wilayah]
        "rows": rows,     # [instIdx, progIdx, strata(0=S1,1=D4), tier(1-5), rankIdx, tahun, exp]
    }

    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    Path(JSON_OUT).write_text(payload, encoding="utf-8")

    # Inject into index.html if present
    if Path(HTML).exists():
        html = Path(HTML).read_text(encoding="utf-8")
        pattern = re.compile(
            r'(<script id="dataset" type="application/json">)(.*?)(</script>)',
            re.DOTALL,
        )
        if pattern.search(html):
            html = pattern.sub(lambda m: m.group(1) + payload + m.group(3), html)
            Path(HTML).write_text(html, encoding="utf-8")
            print(f"Injected dataset into {HTML}")
        else:
            print(f"WARNING: dataset marker not found in {HTML}; only wrote {JSON_OUT}")

    # Summary
    print(f"rows={len(rows)} insts={len(insts)} progs={len(progs)} "
          f"provs={len(provs)} cities={len(cities)} ranks={len(ranks)}")
    print(f"institutions with >1 city in data: {multi_loc}")
    print(f"ranks: {ranks}")
    print(f"dataset.json size: {len(payload):,} bytes ({len(payload)/1024/1024:.2f} MB)")
    tiers = Counter(r[3] for r in rows)
    print(f"tier counts: {dict(sorted(tiers.items()))}")


if __name__ == "__main__":
    main()
