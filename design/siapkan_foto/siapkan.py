"""Menyiapkan foto mobil untuk aplikasi (khusus macOS, perlu Pillow):
    swift potong.swift foto_asli.jpg potongan.png [foto2.jpg potongan2.png ...]
    python siapkan.py potongan.png ../../gambar/foto/<merek>_<tipe>.webp
Latar sudah dibuang oleh potong.swift; di sini foto dikecilkan dan diberi bayangan di lantai."""
import sys

from PIL import Image, ImageDraw, ImageFilter

LEBAR, TEPI = 1200, 40                       # TEPI: ruang untuk bayangan yang memudar
mobil = Image.open(sys.argv[1]).convert("RGBA")
mobil = mobil.crop(mobil.getchannel("A").getbbox())
mobil = mobil.resize((LEBAR - 2 * TEPI, round(mobil.height * (LEBAR - 2 * TEPI) / mobil.width)), Image.LANCZOS)
lebar, tinggi = mobil.size

# Garis bawah mobil: titik terendah tiap kolom, lalu diambil sisi cembungnya supaya kolong ikut gelap
alfa = mobil.getchannel("A").load()
bawah = [(x, max(kolom)) for x in range(0, lebar, 4) if (kolom := [y for y in range(tinggi) if alfa[x, y] > 128])]
sisi = []
for t in bawah:
    while len(sisi) > 1 and ((sisi[-1][0] - sisi[-2][0]) * (t[1] - sisi[-2][1])
                             - (sisi[-1][1] - sisi[-2][1]) * (t[0] - sisi[-2][0])) >= 0:
        sisi.pop()
    sisi.append(t)
naik = tinggi * 0.14
kontur = [(x + TEPI, y + 5) for x, y in sisi] + [(x + TEPI, y - naik) for x, y in reversed(sisi)]

kanvas = Image.new("RGBA", (LEBAR, tinggi + TEPI), (16, 17, 20, 0))
bayangan = Image.new("L", kanvas.size)
ImageDraw.Draw(bayangan).polygon(kontur, fill=190)
kanvas.putalpha(bayangan.filter(ImageFilter.GaussianBlur(11)))
kanvas.alpha_composite(mobil, (TEPI, 0))
kanvas.save(sys.argv[2], quality=84, method=6)
print(sys.argv[2], kanvas.size)
