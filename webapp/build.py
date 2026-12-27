#!/usr/bin/env python3
"""Membangun index.html mandiri dari berkas terjemah v2 (markdown) + template.html.

Pakai:  python3 build.py
Menambah pasal baru: tulis berkas .md dengan format yang sama seperti v2-0x, lalu
tambahkan satu entri ke SUMBER di bawah (id pasal, qism, bab). Berkas sumber hanya dibaca.
"""
import base64, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent  # folder berkas v2

# ---- Daftar berkas sumber ------------------------------------------------
# pasal: daftar id pasal menurut urutan kemunculan di berkas.
SUMBER = [
    dict(file="v2-01-Mukadimah-Qadhi-Iyadh.md", qism="pembuka", bab="muk",
         ids=["muk"], judul="Mukadimah Qadhi 'Iyadh", num="Mukadimah",
         ar="مقدمة المؤلف", pembuka=None),
    dict(file="v2-02-Kepedulian-dan-Rahmah-Nabi.md", qism="q1", bab="q1-b2",
         ids=["q1-b2-p17"], num="Pasal 17", pembuka=dict(
             ar="عَزِيزٌ عَلَيْهِ مَا عَنِتُّمْ حَرِيصٌ عَلَيْكُمْ بِالْمُؤْمِنِينَ رَءُوفٌ رَحِيمٌ",
             tr="Berat terasa olehnya penderitaanmu, sangat menginginkan (kebaikan) bagimu, dan terhadap orang-orang mukmin ia amat belas kasihan lagi penyayang.",
             ref="QS at-Taubah [9]: 128")),
    dict(file="v2-03-Kewajiban-Mencintai-Nabi.md", qism="q2", bab="q2-b2",
         ids=["q2-b2-p1", "q2-b2-p2"], pembukas=[
             dict(ar="قُلْ إِنْ كَانَ آبَاؤُكُمْ وَأَبْنَاؤُكُمْ وَإِخْوَانُكُمْ وَأَزْوَاجُكُمْ وَعَشِيرَتُكُمْ وَأَمْوَالٌ اقْتَرَفْتُمُوهَا",
                  tr="Katakanlah: Jika bapak-bapak kalian, anak-anak kalian, saudara-saudara kalian, istri-istri kalian, kaum keluarga kalian, dan harta yang kalian usahakan... (sampai akhir ayat)",
                  ref="QS at-Taubah [9]: 24"),
             dict(ar="أَنْتَ مَعَ مَنْ أَحْبَبْتَ",
                  tr="Engkau bersama orang yang engkau cintai.",
                  ref="Hadis Anas radhiyallahu 'anhu (status tidak dinilai penerjemah)")]),
    dict(file="v3-04-Wajib-Mengikuti-Nabi.md", qism="q2", bab="q2-b1", ids=["q2-b1-p3"], num="Pasal 3", judul="Wajibnya mengikuti beliau ﷺ"),
    dict(file="v3-05-Pujian-Allah-kepada-Nabi.md", qism="q1", bab="q1-b1", ids=["q1-b1-p1"], num="Pasal 1",
         judul="Pujian Allah kepada beliau ﷺ (dengan Mukadimah Bagian Pertama)"),
    dict(file="v3-06-Nabi-Saksi-dan-Sifat-di-Taurat.md", qism="q1", bab="q1-b1", ids=["q1-b1-p2"], num="Pasal 2",
         judul="Nabi sebagai saksi, dan sifat beliau ﷺ dalam Taurat"),
    dict(file="v3-07-Khitab-yang-Lembut.md", qism="q1", bab="q1-b1", ids=["q1-b1-p3"], num="Pasal 3",
         judul="Khitab Allah kepada Nabi ﷺ yang lembut dan penuh penghormatan"),
    dict(file="v3-08-Sumpah-Allah-demi-Nabi.md", qism="q1", bab="q1-b1", ids=["q1-b1-p4"], num="Pasal 4",
         judul="Sumpah Allah demi kedudukan Nabi ﷺ"),
    dict(file="v3-09-Surah-Adh-Dhuha.md", qism="q1", bab="q1-b1", ids=["q1-b1-p5"], num="Pasal 5",
         judul="Surah ad-Dhuha: enam bentuk kemuliaan"),
    dict(file="v3-20-Salawat-atas-Selain-Nabi.md", qism="q2", bab="q2-b4", ids=["q2-b4-p8"], num="Pasal 8",
         judul="Perbedaan pendapat tentang bersalawat atas selain Nabi ﷺ"),
    dict(file="v3-19-Salam-Disampaikan-kepada-Nabi.md", qism="q2", bab="q2-b4", ids=["q2-b4-p7"], num="Pasal 7",
         judul="Kekhususan beliau: salawat dan salam disampaikan kepada beliau"),
    dict(file="v3-18-Celaan-bagi-yang-Tidak-Bersalawat.md", qism="q2", bab="q2-b4", ids=["q2-b4-p6"], num="Pasal 6",
         judul="Celaan bagi yang tidak bersalawat atas beliau dan dosanya"),
    dict(file="v3-17-Keutamaan-Salawat-dan-Salam.md", qism="q2", bab="q2-b4", ids=["q2-b4-p5"], num="Pasal 5",
         judul="Keutamaan bersalawat dan mengucap salam atas beliau serta mendoakan beliau"),
    dict(file="v3-16-Cara-Bersalawat-dan-Salam.md", qism="q2", bab="q2-b4", ids=["q2-b4-p4"], num="Pasal 4",
         judul="Cara bersalawat dan mengucap salam atas beliau"),
    dict(file="v3-15-Tempat-Dianjurkan-Salawat-dan-Salam.md", qism="q2", bab="q2-b4", ids=["q2-b4-p3"], num="Pasal 3",
         judul="Tempat-tempat yang dianjurkan bersalawat dan salam atas beliau"),
    dict(file="v3-14-Memuliakan-Tempat-dan-Jejak-Nabi.md", qism="q2", bab="q2-b3", ids=["q2-b3-p7"], num="Pasal 7",
         judul="Memuliakan tempat, jejak, dan hal yang berkaitan dengan Nabi ﷺ"),
    dict(file="v3-13-Cinta-dan-Rindu-Para-Salaf.md", qism="q2", bab="q2-b2", ids=["q2-b2-p3"], num="Pasal 3",
         judul="Cinta dan kerinduan para salaf dan imam kepada Nabi ﷺ"),
    dict(file="v3-12-Hukum-Ziarah-Kubur-Nabi.md", qism="q2", bab="q2-b4", ids=["q2-b4-p9"], num="Pasal 9",
         judul="Hukum ziarah kubur Nabi ﷺ, keutamaannya, dan cara mengucap salam"),
    dict(file="v3-11-Adab-Masjid-Nabawi-dan-Keutamaan-Madinah.md", qism="q2", bab="q2-b4", ids=["q2-b4-p10"], num="Pasal 10",
         judul="Adab Masjid Nabawi, serta keutamaan Madinah dan Makkah"),
    dict(file="v3-10-Ayat-Penghibur-Nabi.md", qism="q1", bab="q1-b1", ids=["q1-b1-p6"], num="Pasal 6",
         judul="Ayat-ayat yang menghibur dan menenteramkan Nabi ﷺ"),
]

# ---- Struktur navigasi (Qism > Bab > Pasal). Tambah pasal baru di sini. ----
QISM = [
    dict(id="pembuka", label="Pembuka", title=None, bab=[
        dict(id="muk", label="", title=None, pasal=["muk"])]),
    dict(id="q1", label="Qism 1", title="Pengagungan Allah atas kedudukan Nabi ﷺ", sisa="Bab lain: belum diisi", bab=[
        dict(id="q1-b1", label="Bab 1", title="Pujian Allah ta'ala kepada beliau", pasal=["q1-b1-p1","q1-b1-p2","q1-b1-p3","q1-b1-p4","q1-b1-p5","q1-b1-p6"], sisa="Pasal lain: belum diisi"),
        dict(id="q1-b2", label="Bab 2", title=None, pasal=["q1-b2-p17"], sisa="Pasal lain: belum diisi")]),
    dict(id="q2", label="Qism 2", title=None, sisa="Bab lain: belum diisi", bab=[
        dict(id="q2-b1", label="Bab 1", title=None, pasal=["q2-b1-p3"], sisa="Pasal lain: belum diisi"),
        dict(id="q2-b2", label="Bab 2", title="Luzum mahabbatihi ﷺ (wajibnya mencintai beliau)",
             pasal=["q2-b2-p1", "q2-b2-p2", "q2-b2-p3"], sisa="Pasal lain: belum diisi"),
        dict(id="q2-b3", label="Bab 3", title="Mengagungkan perintah beliau, wajibnya menghormati dan berbakti kepada beliau",
             pasal=["q2-b3-p7"], sisa="Pasal lain: belum diisi"),
        dict(id="q2-b4", label="Bab 4", title="Salawat dan salam atas beliau, hukum dan keutamaannya", pasal=["q2-b4-p3","q2-b4-p4","q2-b4-p5","q2-b4-p6","q2-b4-p7","q2-b4-p8","q2-b4-p9","q2-b4-p10"], sisa="Pasal lain: belum diisi")]),
    dict(id="q3", label="Qism 3", title=None, bab=[], kosong=True),
    dict(id="q4", label="Qism 4", title=None, bab=[], kosong=True),
]

# ---- Label catatan kaki ----------------------------------------------------
# Kunci: 'teks' | 'editor' | 'syarah' | 'penerjemah'. Bendera f=True => "Belum diverifikasi".
OVERRIDE = {  # (awalan berkas, nomor catatan) -> label, bila aturan otomatis tidak pas
    ("v2-01", 2): "editor", ("v2-01", 3): "teks", ("v2-01", 5): "editor",
    ("v2-01", 7): "editor", ("v2-01", 8): "editor", ("v2-01", 12): "editor",
    ("v2-01", 14): "editor", ("v2-03", 6): "editor",
}
UNVERIF = re.compile(
    r"tidak saya (cek|periksa|telusuri|bandingkan)|tidak saya menelusur|belum (saya )?(menelusur|dicek|diverifikasi)|"
    r"perlu dicek|untuk dicek|dicek (lagi )?ke syarah|tidak (saya )?membandingkan|tidak menelusur|tidak saya cek", re.I)


LBL = {"teks": "teks", "penyunting edisi": "editor", "syarah": "syarah", "penerjemah": "penerjemah", "belum diverifikasi": "belum"}
EXPL = re.compile(r"^\*\*\[([^\]]+)\]\*\*")


def label_for(prefix, n, text):
    m = EXPL.match(text)
    if m and m.group(1).lower() in LBL:
        k = LBL[m.group(1).lower()]
        return "teks" if k == "teks" else k
    if (prefix, n) in OVERRIDE:
        return OVERRIDE[(prefix, n)]
    t = re.sub(r"^\W+", "", text).lower()
    if t.startswith(("penyunting edisi", "editor edisi", "menurut penyunting", "menurut catatan penyunting")):
        return "editor"
    if t.startswith(("al-qari", "penjelasan al-qari", "asy-syumunni")):
        return "syarah"
    return "penerjemah"


def note_obj(prefix, n, t):
    if EXPL.match(t):  # label eksplisit di berkas: jangan ditebak
        return dict(l=label_for(prefix, n, t), t=t, f=False, x=True)
    return dict(l=label_for(prefix, n, t), t=t, f=bool(UNVERIF.search(t)))


ARAB = re.compile(r"[\u0600-\u06FF]")


def parse_notes(part):
    notes, cur = {}, None
    for ln in part.splitlines():
        m = re.match(r"\[\^(\d+)\]:\s*(.*)", ln)
        if m:
            cur = int(m.group(1)); notes[cur] = m.group(2)
        elif cur is not None and ln.strip():
            notes[cur] += "\n" + re.sub(r"^\s{2,4}", "", ln)
    return notes


def paras(lines):
    out, buf = [], []
    for ln in lines:
        if ln.strip():
            buf.append(ln.strip())
        elif buf:
            out.append("\n".join(buf)); buf = []
    if buf:
        out.append("\n".join(buf))
    return out


def build_file(s):
    text = (SRC / s["file"]).read_text(encoding="utf-8")
    prefix = s["file"][:5]
    head, _, notes_part = text.partition("\n## Catatan kaki")
    notes = parse_notes(notes_part)
    chunks = re.split(r"\n---\n", head)
    meta = [re.sub(r"\*\*|\*", "", l).strip() for l in chunks[0].splitlines() if l.startswith("**") and not l.startswith("**Format catatan")]
    pengantar = None
    pasal_list, cur = [], None
    ids = list(s["ids"])
    for ch in chunks[1:]:
        ch = ch.strip("\n")
        if ch.lstrip().startswith(">"):
            body = [re.sub(r"^>\s?", "", l) for l in ch.splitlines()]
            body = [l for l in body if l.strip() and "PENGANTAR" not in l]
            pengantar = " ".join(l.strip() for l in body)
            continue
        lines = ch.splitlines()
        heading = None
        for i, l in enumerate(lines):
            if l.startswith("## "):
                heading = l[3:].strip(); lines.pop(i); break
        before, tr = lines, []
        if "**Terjemah:**" in [l.strip() for l in lines]:
            k = [l.strip() for l in lines].index("**Terjemah:**")
            before, tr = lines[:k], lines[k + 1:]
        blocks = paras(before)
        pre = [b for b in blocks if not ARAB.search(b)]
        ar = [b for b in blocks if ARAB.search(b)]
        trp = paras(tr)
        if not (ar or trp or pre):
            continue
        new_pasal = heading and re.match(r"Pasal \d+", heading)
        if cur is None or new_pasal:
            cur = dict(id=ids.pop(0), sections=[], title=None, sub=None, arTitle=None)
            pasal_list.append(cur)
            if new_pasal:
                m = re.match(r"Pasal (\d+)(?: \((\w+)\))?: (.*)", heading)
                cur["numHint"] = "Pasal %s" % m.group(1)
                cur["awal"] = bool(m.group(2))
                cur["title"] = m.group(3)
                heading = None
        # judul Arab pasal (baris "الفصل ...") dan judul Indonesia (paragraf tebal pertama)
        if not cur["sections"] and ar and re.match(r"^(الْفَصْل|الفصل)", ar[0]):
            cur["arTitle"] = ar.pop(0)
        if not cur["sections"] and trp and re.fullmatch(r"\*\*Pasal.*\*\*", trp[0]):
            cur["sub"] = trp.pop(0).strip("*")
        if (cur["sub"] is None) and ar is not None and False:
            pass
        cur["sections"].append(dict(h=heading, pre=pre, ar=ar, tr=trp))
    # catatan kaki -> pasal yang merujuknya
    for p in pasal_list:
        blob = json.dumps(p["sections"], ensure_ascii=False)
        p["notes"] = {}
        for n in sorted({int(x) for x in re.findall(r"\[\^(\d+)\]", blob)}):
            if n in notes:
                p["notes"][n] = note_obj(prefix, n, notes[n])
    used = {n for p in pasal_list for n in p["notes"]}
    for n in sorted(set(notes) - used):  # catatan yatim -> pasal pertama
        pasal_list[0]["notes"][n] = note_obj(prefix, n, notes[n])
    pasal_list[0]["pengantar"] = pengantar
    return pasal_list, meta


def main():
    pasal = {}
    for s in SUMBER:
        plist, meta = build_file(s)
        pembukas = s.get("pembukas") or [s.get("pembuka")] * len(plist)
        for i, p in enumerate(plist):
            pb = pembukas[i] if i < len(pembukas) else None
            if pb:
                assert pb["ar"] in "\n".join("\n".join(sec["ar"]) for sec in p["sections"]) or pb["ar"].split()[0] in " ".join(" ".join(sec["ar"]) for sec in p["sections"]), "pembuka tidak ditemukan di teks: " + pb["ref"]
            num = p.get("numHint") or s["num"]
            judul = p["title"] or s.get("judul") or (p["sub"] or "").split(": ", 1)[-1]
            if p["sub"] and not p["title"] and not s.get("judul"):
                judul = p["sub"].split(": ", 1)[-1]
            pasal[p["id"]] = dict(
                id=p["id"], num=num + (" (bagian awal)" if p.get("awal") else ""),
                judul=judul, ar=p["arTitle"] or s.get("ar"), sub=(p["sub"] if s.get("judul") else None),
                pembuka=pb, meta=meta, pengantar=p.get("pengantar"),
                sections=p["sections"], notes={str(k): v for k, v in p["notes"].items()})
    data = dict(qism=QISM, pasal=pasal)
    tpl = (HERE / "template.html").read_text(encoding="utf-8")
    f4 = base64.b64encode((HERE / "fonts/amiri-arabic-400.woff2").read_bytes()).decode()
    f7 = base64.b64encode((HERE / "fonts/amiri-arabic-700.woff2").read_bytes()).decode()
    out = (tpl.replace("__FONT400__", f4).replace("__FONT700__", f7)
              .replace("__DATA__", json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")))
    (HERE / "index.html").write_text(out, encoding="utf-8")
    docs = HERE.parent / "docs"; docs.mkdir(exist_ok=True)  # untuk GitHub Pages (main /docs)
    (docs / "index.html").write_text(out, encoding="utf-8")
    print("index.html:", len(out) // 1024, "KB;", len(pasal), "pasal")
    for pid, p in pasal.items():
        print(" ", pid, "|", p["num"], "|", p["judul"], "|", len(p["sections"]), "bagian |", len(p["notes"]), "catatan")
        for n, nt in p["notes"].items():
            print("     ", n, nt["l"], "(belum diverifikasi)" if nt["f"] else "", "|", nt["t"][:60].replace("\n", " "))


if __name__ == "__main__":
    main()
