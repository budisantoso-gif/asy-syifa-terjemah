# Asy-Syifa bi Ta'rif Huquq al-Mushthafa — terjemah Indonesia (draf)

Draf terjemah dan pembaca web offline untuk kitab Qadhi 'Iyadh. Terjemah masih draf: perlu dicocokkan dengan teks sumber (Shamela) dan ditelaah pihak yang berilmu sebelum dijadikan rujukan atau dibagikan.

- `v2-*.md` — terjemah sampel versi 2 (sumber isi webapp). Berkas tanpa `v2-` adalah versi awal.
- `00-Keputusan-Penerjemahan.md`, `04-Glossary-Awal.md`, `05-Style-Guide-Terjemahan.md`, `06-Perubahan-v2.md` — keputusan, glosarium, panduan gaya.
- `webapp/` — pembaca satu file. Buka `webapp/index.html` di browser (tanpa internet).

## Membangun ulang webapp
```bash
cd webapp && python3 build.py
```
Menambah pasal: tulis berkas `.md` berformat sama seperti `v2-0x`, daftarkan di `SUMBER` dan `QISM` dalam `webapp/build.py`.

Font Arab: Amiri (SIL OFL 1.1).
