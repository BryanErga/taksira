"""Hal tampilan yang dipakai di lebih dari satu tempat: nama aplikasi, gambar mobil, ikon, dan pita kisaran."""
import base64
from functools import cache
from pathlib import Path

from taksiran import pound

FOLDER = Path(__file__).parent
NAMA_APP = "Taksira"

# Foto pertama tiap merek tampil sebelum tipenya dipilih, jadi foto baru ditaruh setelah yang lama.
# Foto asli per tipe, berkasnya gambar/foto/<merek>_<tipe>.webp: (nama mobil, judul berkas di Wikimedia Commons).
# Karya Vauxford, CC BY-SA 4.0, kecuali yang ada di PEMBUAT_LAIN. Lisensinya mewajibkan nama fotografer, jadi daftar ini tampil di
# halaman Tentang.
FOTO = {
    "audi_a3": ("Audi A3 2019", "2019 Audi A3 SE Technik 30 TDi 1.6.jpg"),
    "audi_a4": ("Audi A4 2019", "2019 Audi A4 S Line 40 TFSi S-A 2.0.jpg"),
    "audi_q3": ("Audi Q3 2019", "2019 Audi Q3 S Line 45 TFSi Quattro 2.0 Front.jpg"),
    "audi_a1": ("Audi A1 2019", "2019 Audi A1 S-Line Competition 40 TFSi 2.0 Front.jpg"),
    "audi_q5": ("Audi Q5 2017", "2017 Audi Q5 S Line TFSi Quattro 2.0 Front.jpg"),
    "audi_a5": ("Audi A5 2012", "2012 Audi A5 S Line Black Edition 2.0 Front.jpg"),
    "audi_q2": ("Audi Q2 2017", "2017 Audi Q2 Sport TDi 1.6 Front.jpg"),
    "audi_a6": ("Audi A6 2018", "2018 Audi A6 Sport 40 TDi S-A 2.0.jpg"),
    "audi_q7": ("Audi Q7 2017", "2017 Audi Q7 S Line TDi Quattro Automatic 3.0.jpg"),
    "audi_tt": ("Audi TT 2019", "2019 Audi TT Sport 40 TFSi S-A 2.0 Front.jpg"),
    "audi_a8": ("Audi A8 2018", "2018 Audi A8 50 TDi Quattro Automatic 3.0.jpg"),
    "audi_a7": ("Audi A7 2017", "2017 Audi A7 Sportback Front.jpg"),
    "audi_q8": ("Audi Q8 2018", "2018 Audi Q8 S Line 50 TDi Quattro 3.0 Front.jpg"),
    "bmw_1-series": ("BMW 1 Series 2019", "2019 BMW 116d SE Business 1.5 Front.jpg"),
    "bmw_3-series": ("BMW 3 Series 2018", "2018 BMW 330e M Sport Shadow Edition 2.0 Front.jpg"),
    "bmw_2-series": ("BMW 2 Series 2017", "2017 BMW 218d Luxury Automatic 2.0.jpg"),
    "bmw_5-series": ("BMW 5 Series 2018", "2018 BMW 520d M Sport Automatic 2.0 (1).jpg"),
    "bmw_4-series": ("BMW 4 Series 2016", "2016 BMW 420i Gran Coupe M Sport Automatic 2.0 Front.jpg"),
    "bmw_x1": ("BMW X1 2020", "2020 BMW X1 sDrive18i xLine Automatic facelift 1.5 Front.jpg"),
    "bmw_x3": ("BMW X3 2018", "2018 BMW X3 xDrive30d M Sport Automatic 3.0 Front.jpg"),
    "bmw_x5": ("BMW X5 2016", "2016 BMW X5 xDrive40d M Sport Automatic 3.0 Front.jpg"),
    "bmw_x2": ("BMW X2 2018", "2018 BMW X2 xDrive20d M Sport X Automatic 2.0 Front.jpg"),
    "bmw_x4": ("BMW X4 2019", "2019 BMW X4 M Competition Automatic 3.0 Front.jpg"),
    "bmw_m4": ("BMW M4 2014", "2014 BMW M4 3.0 Front.jpg"),
    "bmw_6-series": ("BMW 6 Series 2016", "2016 BMW 640D M Sport Automatic 3.0.jpg"),
    "bmw_z4": ("BMW Z4 2019", "2019 BMW Z4 M40i Front.jpg"),
    "bmw_x6": ("BMW X6 2018", "2018 BMW X6 xDrive30d M Sport Automatic 3.0 Front.jpg"),
    "bmw_7-series": ("BMW 7 Series 2016", "2016 BMW 730ld Automatic 3.0 Front.jpg"),
    "bmw_x7": ("BMW X7 2019", "2019 BMW X7 M50d Automatic 3.0 Front.jpg"),
    "ford_fiesta": ("Ford Fiesta 2017", "2017 Ford Fiesta Titanium Turbo 1.0 Front.jpg"),
    "ford_focus": ("Ford Focus 2018", "2018 Ford Focus Titanium EcoBoost 1.0 Front.jpg"),
    "ford_kuga": ("Ford Kuga 2017", "2017 Ford Kuga Titanium 1.5 Front.jpg"),
    "ford_ecosport": ("Ford EcoSport 2018", "2018 Ford Ecosport ST-Line TDCi 1.5.jpg"),
    "ford_mondeo": ("Ford Mondeo 2018", "2018 Ford Mondeo Titanium Edition ECOnetic 2.0 Front.jpg"),
    "ford_mustang": ("Ford Mustang 2017", "2017 Ford Mustang EcoBoost 2.3 Front.jpg"),
    "ford_streetka": ("Ford Streetka 2004", "2004 Ford StreetKa Luxury 1.6 Front.jpg"),
    "ford_ka+": ("Ford Ka+ 2018", "2018 Ford KA+ Active Front (2).jpg"),
    "ford_c-max": ("Ford C-MAX 2018", "2018 Ford C-Max Titanium TDCi Automatic 1.5.jpg"),
    "ford_b-max": ("Ford B-MAX 2017", "2017 Ford B-Max Titanium Navigator 1.6 Front.jpg"),
    "ford_s-max": ("Ford S-MAX 2017", "2017 Ford S-Max Vignale TDCi Automatic 2.0.jpg"),
    "ford_galaxy": ("Ford Galaxy 2018", "2018 Ford Galaxy Titanium X TDCi 2.0 Front.jpg"),
    "ford_edge": ("Ford Edge 2019", "2019 Ford Edge facelift Front.jpg"),
    "ford_ka": ("Ford KA 2012", "2012 Ford Ka Studio 1.2 Front.jpg"),
    "ford_puma": ("Ford Puma 2019", "2019 Ford Puma ST-Line X First Edition EcoBoost Hybrid 1.0 Front.jpg"),
    "ford_tourneo-custom": ("Ford Tourneo Custom 2018", "2018 Ford Tourneo Custom Titanium X TDCi 2.0 Front.jpg"),
    "ford_grand-tourneo-connect": ("Ford Grand Tourneo Connect 2015", "2015 Ford Grand Tourneo Connect Zetec 1.5 Front.jpg"),
    "ford_grand-c-max": ("Ford Grand C-MAX 2015", "2015 Ford Grand C-Max Titanium X TDCi - 1997cc 2.0 (150PS) Diesel - Red Rush Metallic - 08-2024, Front.jpg"),
    "hyundai_i10": ("Hyundai I10 2020", "2020 Hyundai i10 Premium 1.0 (1).jpg"),
    "hyundai_i30": ("Hyundai I30 2017", "2017 Hyundai i30 SE NAV CRDi 1.6 Front.jpg"),
    "hyundai_tucson": ("Hyundai Tucson 2018", "2018 Hyundai Tucson Premium SE CRDi 2WD facelift 2.0 Front.jpg"),
    "hyundai_i40": ("Hyundai I40 2015", "2015 Hyundai i40 Premium CRDi Blue Drive 1.7 Front.jpg"),
    "hyundai_i20": ("Hyundai I20 2015", "2015 Hyundai i20 SE Automatic 1.4 Front.jpg"),
    "hyundai_kona": ("Hyundai Kona 2017", "2017 Hyundai Kona Premium SE 1.0 Front.jpg"),
    "hyundai_ioniq": ("Hyundai Ioniq 2018", "2018 Hyundai Ioniq Premium SE PHEV S-A 1.6 Front.jpg"),
    "hyundai_santa-fe": ("Hyundai Santa Fe 2018", "2018 Hyundai Santa Fe Premium SE CRDi Automatic 2.2.jpg"),
    "hyundai_ix20": ("Hyundai IX20 2013", "2013 Hyundai ix20 1.4.jpg"),
    "hyundai_i800": ("Hyundai I800 2019", "2019 Hyundai i800 SE CRDi Automatic 2.5 Front.jpg"),
    "hyundai_ix35": ("Hyundai IX35 2013", "2013 Hyundai ix35 Premium 2WD CRDi 1.7.jpg"),
    "mercedes_a-class": ("Mercedes A Class 2018", "2018 Mercedes-Benz A180d Sport Executive Automatic 1.5 Front.jpg"),
    "mercedes_c-class": ("Mercedes C Class 2014", "2014 Mercedes-Benz C200 SE Executive Automatic 2.0 Front.jpg"),
    "mercedes_e-class": ("Mercedes E Class 2016", "2016 Mercedes-Benz E220d AMG Line Premium+ 2.0 Front.jpg"),
    "mercedes_glc-class": ("Mercedes GLC Class 2018", "2018 Mercedes-Benz GLC 250d 4MATIC AMG Line Premium Automatic 2.1 Front.jpg"),
    "mercedes_gla-class": ("Mercedes GLA Class 2015", "2015 Mercedes-Benz GLA 200 AMG Line CDi 4MATIC 2.1 Front.jpg"),
    "mercedes_b-class": ("Mercedes B Class 2018", "2018 Mercedes-Benz B220d Exclusive Edition 2.1 Front.jpg"),
    "mercedes_gle-class": ("Mercedes GLE Class 2016", "2016 Mercedes-Benz GLE 250 Diesel 4MATIC AMG Line Premium 2.1 Front.jpg"),
    "mercedes_cls-class": ("Mercedes CLS Class 2011", "2011 Mercedes-Benz CLS 350 CDi BlueEFFICIENCY SP 3.0 Front.jpg"),
    "mercedes_s-class": ("Mercedes S Class 2019", "2019 Mercedes-Benz S350d L AMG Line Executive 3.0 Front.jpg"),
    "mercedes_v-class": ("Mercedes V Class 2018", "2018 Mercedes-Benz V250d AMG Line Automatic 2.1 Front.jpg"),
    "mercedes_gl-class": ("Mercedes GL Class 2012", "2012 Mercedes-Benz GL350 BlueEfficiency CDi 3.0 Front.jpg"),
    "mercedes_slk": ("Mercedes SLK 2010", "2010 Mercedes-Benz SLK 200 Kompressor Automatic 1.8 Front.jpg"),
    "mercedes_cla-class": ("Mercedes CLA Class 2013", "2013 Mercedes-Benz CLA 220 AMG Sport CDi Automatic 2.1 Front.jpg"),
    "mercedes_m-class": ("Mercedes M Class 2010", "2010 Mercedes-Benz ML300 CDi BlueEFFICIENCY Automatic 3.0.jpg"),
    "mercedes_x-class": ("Mercedes X-CLASS 2018", "2018 Mercedes-Benz X250 Power D 4MATIC Automatic 2.3 Front.jpg"),
    "mercedes_sl-class": ("Mercedes SL350", "Mercedes-Benz SL350 (R231) front.JPG"),
    "mercedes_gls-class": ("Mercedes GLS Class 2017", "2017 Mercedes-Benz GLS 450 wagon (White), front left.jpg"),
    "skoda_fabia": ("Skoda Fabia 2018", "2018 Skoda Fabia SE MPi 1.0 Front.jpg"),
    "skoda_octavia": ("Skoda Octavia 2018", "2018 Skoda Octavia SE TDi S-A 1.6 Front.jpg"),
    "skoda_superb": ("Skoda Superb 2018", "2018 Skoda Superb SE L Executive TSi 1.4.jpg"),
    "skoda_kodiaq": ("Skoda Kodiaq 2017", "2017 Skoda Kodiaq TDi SCR 4x4 2.0.jpg"),
    "skoda_yeti-outdoor": ("Skoda Yeti Outdoor 2015", "2015 Skoda Yeti Outdoor SE TDi CR 4X4 2.0.jpg"),
    "skoda_karoq": ("Skoda Karoq 2018", "2018 Skoda Karoq SE TSi S-A 1.0 Front.jpg"),
    "skoda_yeti": ("Skoda Yeti 2011", "2011 Skoda Yeti S TSi 1.2 Front.jpg"),
    "skoda_kamiq": ("Skoda Kamiq 2019", "2019 Skoda Kamiq SE L TSi 1.0 Front.jpg"),
    "skoda_citigo": ("Skoda Citigo 2018", "2018 Skoda Citigo SE MPi 1.0 Front.jpg"),
    "skoda_scala": ("Skoda Scala 2019", "2019 Skoda Scala SE TDi 1.6 Front (1).jpg"),
    "skoda_rapid": ("Skoda Rapid 2014", "2014 Skoda Rapid SE Connect TSi 1.2 Front.jpg"),
    "toyota_auris": ("Toyota Auris 2017", "2017 Toyota Auris Design TSS Hybrid VVt-i CVT 2.0 Front.jpg"),
    "toyota_aygo": ("Toyota Aygo 2018", "2018 Toyota Aygo x-play VVT-i CVT 1.0 Front.jpg"),
    "toyota_yaris": ("Toyota Yaris 2018", "2018 Toyota Yaris Design VVT-I HEV CVT 1.5 Front.jpg"),
    "toyota_c-hr": ("Toyota C-HR 2017", "2017 Toyota C-HR Excel HEV CVT 1.8 Front.jpg"),
    "toyota_rav4": ("Toyota RAV4 2013", "2013 Toyota RAV4 Invincible D-4D Automatic 2.2 Front.jpg"),
    "toyota_avensis": ("Toyota Avensis 2017", "2017 Toyota Avensis Business Edition facelift 2.0 Front.jpg"),
    "toyota_hilux": ("Toyota Hilux 2016", "2016 Toyota HiLux Invincible D-4D 4WD 2.4 Front.jpg"),
    "toyota_gt86": ("Toyota GT86 2017", "2017 Toyota GT86 PRO D-4S 2.0 Front.jpg"),
    "toyota_land-cruiser": ("Toyota Land Cruiser 2016", "2016 Toyota Land Cruiser Icon D-4D Automatic 2.8.jpg"),
    "toyota_proace-verso": ("Toyota PROACE VERSO 2017", "2017 Toyota ProAce Verso Shuttle Li Diesel 2.0.jpg"),
    "toyota_supra": ("Toyota Supra 2019", "2019 Toyota Supra Pro Automatic 3.0 Front.jpg"),
    "toyota_urban-cruiser": ("Toyota Urban Cruiser 2011", "2011 Toyota Urban Cruiser D-4d 1.4 Front.jpg"),
    "toyota_corolla": ("Toyota Corolla 2019", "2019 Toyota Corolla Design VVT-i HEV 1.8 Front.jpg"),
    "toyota_prius": ("Toyota Prius 2016", "2016 Toyota Prius Excel VVT-I CVT 1.8.jpg"),
    "toyota_verso": ("Toyota Verso 2014", "2014 Toyota Verso Excel D-4d 1.6 facelift Front.jpg"),
    "vauxhall_astra": ("Vauxhall Astra 2018", "2018 Vauxhall Astra SRi Turbo 1.4.jpg"),
    "vauxhall_corsa": ("Vauxhall Corsa 2018", "2018 Vauxhall Corsa Energy AC 1.4 Front.jpg"),
    "vauxhall_insignia": ("Vauxhall Insignia 2018", "2018 Vauxhall Insignia SRi NAV Turbo 1.5 Front.jpg"),
    "vauxhall_mokka-x": ("Vauxhall Mokka X 2017", "2017 Vauxhall Mokka X Front.jpg"),
    "vauxhall_mokka": ("Vauxhall Mokka 2016", "2016 Vauxhall Mokka Exclusiv Turbo 1.4.jpg"),
    "vauxhall_crossland-x": ("Vauxhall Crossland X 2018", "2018 Vauxhall Crossland X SE NAV Ecotec 1.6 Front.jpg"),
    "vauxhall_zafira": ("Vauxhall Zafira 2017", "2017 Vauxhall Zafira Tourer SRi CDTi 2.0 Front.jpg"),
    "vauxhall_grandland-x": ("Vauxhall Grandland X 2018", "2018 Vauxhall Grandland X Sport Nav Turbo 1.2 Front.jpg"),
    "vauxhall_adam": ("Vauxhall Adam 2014", "2014 Vauxhall Adam JAM 1.2 Front.jpg"),
    "vauxhall_viva": ("Vauxhall Viva 2016", "2016 Vauxhall Viva SE 1.0.jpg"),
    "vauxhall_meriva": ("Vauxhall Meriva 2017", "2017 Vauxhall Meriva Life 1.4.jpg"),
    "vauxhall_combo-life": ("Vauxhall Combo Life 2019", "2019 Vauxhall Combo Life Design CDTi 1.5 Front.jpg"),
    "vauxhall_gtc": ("Vauxhall GTC 2012", "2012 Vauxhall Astra GTC SRi CDTi 2.0.jpg"),
    "vauxhall_zafira-tourer": ("Vauxhall Zafira Tourer 2017", "2017 Vauxhall Zafira Tourer SRi CDTi 2.0 Front.jpg"),
    "volkswagen_golf": ("Volkswagen Golf 2018", "2018 Volkswagen Golf R-Line TSi EVO S-A 1.5 Front.jpg"),
    "volkswagen_polo": ("Volkswagen Polo 2018", "2018 Volkswagen Polo SE 1.0 Front.jpg"),
    "volkswagen_tiguan": ("Volkswagen Tiguan 2018", "2018 Volkswagen Tiguan R-Line TSi BlueMotion 4Motion 2.0 Front.jpg"),
    "volkswagen_passat": ("Volkswagen Passat 2019", "2019 Volkswagen Passat R-Line TDi 2.0 Front.jpg"),
    "volkswagen_up": ("Volkswagen Up 2012", "2012 Volkswagen UP! White 1.0 Front.jpg"),
    "volkswagen_t-roc": ("Volkswagen T-Roc 2018", "2018 Volkswagen T-Roc Front (2).jpg"),
    "volkswagen_touran": ("Volkswagen Touran 2018", "2018 Volkswagen Touran 1.6.jpg"),
    "volkswagen_touareg": ("Volkswagen Touareg 2019", "2019 Volkswagen Touareg V6 R-Line Tech TD 3.0 Front.jpg"),
    "volkswagen_t-cross": ("Volkswagen T-Cross 2019", "2019 Volkswagen T-Cross R-Line TSi 1.0 Front.jpg"),
    "volkswagen_sharan": ("Volkswagen Sharan 2014", "2014 Volkswagen Sharan SE BlueMotion TDi 2.0 Front.jpg"),
    "volkswagen_arteon": ("Volkswagen Arteon 2018", "2018 Volkswagen Arteon 2.0.jpg"),
    "volkswagen_scirocco": ("Volkswagen Scirocco 2015", "2015 Volkswagen Scirocco GT BlueMotion Tech 2.0.jpg"),
    "volkswagen_golf-sv": ("Volkswagen Golf SV 2018", "2018 Volkswagen Golf Sportsvan GT TSi BlueMotion 1.5 Front.jpg"),
    "volkswagen_amarok": ("Volkswagen Amarok 2017", "2017 Volkswagen Amarok Highline V6 TDi facelift 3.0.jpg"),
    "volkswagen_cc": ("Volkswagen CC 2015", "2015 Volkswagen CC R Line BlueMotion TDi S-A 2.0 Front.jpg"),
    "volkswagen_tiguan-allspace": ("Volkswagen Tiguan Allspace 2018", "2018 Volkswagen Tiguan Allspace SE NAV TD 2.0 Front.jpg"),
    "volkswagen_beetle": ("Volkswagen Beetle 2017", "2017 Volkswagen Beetle R Line TDi BlueMotion 2.0 Front.jpg"),
    "volkswagen_caddy-maxi-life": ("Volkswagen Caddy Maxi Life 2017", "2017 Volkswagen Caddy Maxi C20 Life TDi S 2.0 Front.jpg"),
}
PEMBUAT_LAIN = {  # foto yang bukan karya Vauxford: (nama pembuat, lisensi, alamat lisensi)
    "mercedes_sl-class": ("Tokumeigakarinoaoshima", "CC0", "https://creativecommons.org/publicdomain/zero/1.0"),
    "ford_grand-c-max": ("Harvey Bold", "CC BY 4.0", "https://creativecommons.org/licenses/by/4.0"),
    "mercedes_gls-class": ("Mr.choppers", "CC BY-SA 3.0", "https://creativecommons.org/licenses/by-sa/3.0"),
}
FOTO_AWAL = "volkswagen_golf"  # sebelum merek dipilih
SILUET = "siluet"  # gambar/siluet.svg, dipakai untuk tipe yang fotonya belum ada


@cache
def gambar(berkas):
    """Isi berkas gambar sebagai alamat data, karena st.html membuang tag <svg>."""
    jenis = "webp" if berkas.endswith(".webp") else "svg+xml"
    return f"data:image/{jenis};base64," + base64.b64encode((FOLDER / berkas).read_bytes()).decode()


def kunci_foto(merek, tipe):
    return f"{merek}_{tipe}".lower().replace(" ", "-")


def pilih_foto(merek, tipe):
    """Foto tipe itu sendiri, atau siluet kalau belum ada. Foto tipe lain tidak dipakai: pengguna bisa mengira
    salah pilih mobil."""
    if not merek:
        return FOTO_AWAL
    if not tipe:  # merek sudah dipilih, tipenya belum: foto pertama merek itu
        return next(kunci for kunci in FOTO if kunci.startswith(merek + "_"))
    kunci = kunci_foto(merek, tipe)
    return kunci if kunci in FOTO else SILUET


def foto_mobil(kunci, kelas=""):
    berkas, nama = ("gambar/siluet.svg", "Siluet mobil") if kunci == SILUET else (f"gambar/foto/{kunci}.webp", FOTO[kunci][0])
    return f'<div class="mobil {kelas}"><img src="{gambar(berkas)}" alt="{nama}"></div>'


def ikon(nama):
    """Ikon Material Symbols, huruf ikon yang sudah dibawa Streamlit."""
    return f'<i class="ikon" aria-hidden="true">{nama}</i>'


def kotak_data(isi):
    """Kotak kecil berikon: (ikon, nama, nilai)."""
    return "".join(f'<div class="kotak">{ikon(gbr)}<span>{nama}</span><strong>{nilai}</strong></div>' for gbr, nama, nilai in isi)


def kartu_harga(harga, rendah, tinggi):
    """Harga dan kisaran acuan. Skala pita 50% sampai 150% dari taksiran, jadi kisaran lebar memang terlihat lebih lebar."""
    posisi = lambda n: (n / harga - 0.5) * 100
    return (f'<div class="harga"><div><span>Taksiran harga iklan</span><strong>{pound(harga)}</strong></div>'
            f'<div class="kisaran" style="--awal:{posisi(rendah):.1f}%;--akhir:{posisi(tinggi):.1f}%">'
            f'<span>Kisaran acuan</span><div class="skala"><i></i><b></b></div>'
            f'<p><strong>{pound(rendah)}</strong> sampai <strong>{pound(tinggi)}</strong></p></div></div>')
