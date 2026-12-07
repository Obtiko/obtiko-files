#!/usr/bin/env python3
"""Obtiko - توليد أغلفة الكتب (قائمة الكتب مضمّنة، لا تحتاج أي مسار)."""
import re, sys, tempfile, urllib.parse, urllib.request
from pathlib import Path
try:
    import fitz
except ImportError:
    sys.exit("pymupdf غير مثبتة")

BASE = "https://obtiko.github.io/obtiko-files/"
# (اسم الملف, رقم صفحة الغلاف, هل له غلاف يدوي)
BOOKS = [
 [
  "arabic-final-review-haygoun.pdf",
  1,
  false
 ],
 [
  "arabic-nawabigh-science.pdf",
  3,
  false
 ],
 [
  "english-summary-mansouri.pdf",
  1,
  false
 ],
 [
  "history-geo-purple-bournan-v5.pdf",
  1,
  false
 ],
 [
  "islamic-purple-series.pdf",
  3,
  false
 ],
 [
  "islamic-review-chamseddine.pdf",
  1,
  false
 ],
 [
  "math-silver-complex-numbers.pdf",
  1,
  false
 ],
 [
  "math-silver-exercises-v4.pdf",
  3,
  false
 ],
 [
  "math-silver-probabilities-v4.pdf",
  2,
  false
 ],
 [
  "math-silver-sequences-nourddine.pdf",
  1,
  false
 ],
 [
  "nasri-anglais-2.pdf",
  1,
  false
 ],
 [
  "science-methodology-ketfi.pdf",
  1,
  false
 ],
 [
  "Al-Huda in Mathematics.pdf",
  1,
  false
 ],
 [
  "Al-Mughni in History and Geography - 3rd Year.pdf",
  1,
  false
 ],
 [
  "chapitre1al3emlaq.pdf",
  1,
  false
 ],
 [
  "Click_maths_3as.pdf",
  1,
  false
 ],
 [
  "El_djadid_math_3AS.pdf",
  1,
  false
 ],
 [
  "El_djadid_math_Partie2_3AS.pdf",
  1,
  false
 ],
 [
  "El_djadid_math_Partie3_3AS.pdf",
  1,
  false
 ],
 [
  "El_hadite_maths_3as.pdf",
  1,
  false
 ],
 [
  "El_meyasser_maths_3AS.pdf",
  1,
  false
 ],
 [
  "Final BAC Revison Arabic.pdf",
  1,
  false
 ],
 [
  "Final BAC Revison MATH.pdf",
  1,
  false
 ],
 [
  "Final BAC Revison Physique.pdf",
  1,
  false
 ],
 [
  "Final_BAC_Revison_Science.pdf",
  1,
  false
 ],
 [
  "math3as-baz.pdf",
  1,
  false
 ],
 [
  "Motameyez_maths_nom_com_3AS.pdf",
  1,
  false
 ],
 [
  "success-key-3SE.pdf",
  1,
  false
 ],
 [
  "Success Visa in Physical Sciences - Part 1.pdf",
  1,
  false
 ],
 [
  "Success Visa in Physical Sciences - Part 2.pdf",
  1,
  false
 ],
 [
  "Success Visa in Physical Sciences - Part 3.pdf",
  1,
  true
 ]
]
W = 360

def slug(name):
    s = re.sub(r"[^A-Za-z0-9]+", "-", Path(name).stem).strip("-").lower()
    return s or "cover"

def get_pdf(name):
    local = Path(name)
    if local.exists():
        return local
    cache = Path(tempfile.gettempdir()) / "obtiko_pdf_cache"
    cache.mkdir(exist_ok=True)
    dest = cache / name
    if not dest.exists() or dest.stat().st_size == 0:
        req = urllib.request.Request(BASE + urllib.parse.quote(name), headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=180) as r:
            dest.write_bytes(r.read())
    return dest

def main():
    out = Path("covers"); out.mkdir(exist_ok=True)
    ok = fail = 0
    for name, page, manual in BOOKS:
        if manual:
            print("- تخطي (غلاف يدوي):", name); continue
        dest = out / (slug(name) + ".jpg")
        if dest.exists():
            print("= موجود:", dest.name); ok += 1; continue
        try:
            doc = fitz.open(get_pdf(name))
            pg = doc[min(page, len(doc)) - 1]
            z = W / pg.rect.width
            pix = pg.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False)
            try: data = pix.tobytes("jpeg", jpg_quality=72)
            except TypeError: data = pix.tobytes("jpeg")
            dest.write_bytes(data); doc.close()
            print("+", dest.name, str(len(data)//1024) + "KB"); ok += 1
        except Exception as e:
            print("!! فشل:", name, "-", e); fail += 1
    print("\nانتهى: نجح %d - فشل %d" % (ok, fail))

main()
