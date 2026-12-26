import base64
import html

import streamlit as st

from taksiran import (PELUANG_BIASA, PELUANG_SULIT, ada_di_data, angka_id, angka_lazim, baca_bulat, baca_desimal,
                      muat_lazim, muat_model, muat_tipe_jarang, pound, rentang_tahun, tahun_di_data, taksir)
from tampilan import FOTO, NAMA_APP, SILUET, foto_mobil, gambar, ikon, kartu_harga, kotak_data, pilih_foto

# Nama tampil di layar. Kuncinya adalah nilai yang dikenal model.
MEREK = {"audi": "Audi", "bmw": "BMW", "ford": "Ford", "hyundai": "Hyundai", "mercedes": "Mercedes",
         "skoda": "Skoda", "toyota": "Toyota", "vauxhall": "Vauxhall", "volkswagen": "Volkswagen"}
# Sama dengan data latih: transmisi "Other" dibuang dan "Electric" digabung ke "Hybrid" (notebook sederhana 3.1 dan 3.2)
TRANSMISI = {"Manual": "Manual", "Automatic": "Otomatis", "Semi-Auto": "Semi-otomatis"}
BAHAN_BAKAR = {"Petrol": "Bensin", "Diesel": "Diesel", "Hybrid": "Hybrid", "Other": "Lainnya"}


@st.cache_resource
def model_tersimpan():
    return muat_model()


@st.cache_resource
def lazim_tersimpan():
    return muat_lazim()


@st.cache_resource
def jarang_tersimpan():
    return muat_tipe_jarang()


saved = model_tersimpan()
lazim = lazim_tersimpan()
rentang = rentang_tahun(lazim)
batas = saved["ranges"]

# Semua kotak yang diketahui pengguna dimulai kosong: isian contoh yang lupa diganti membuat taksiran bergeser.
# Streamlit melupakan nilai kotak yang tidak digambar, jadi isian pengguna kami simpan sendiri.
# Kotak angka disimpan sebagai teks apa adanya
ISIAN_AWAL = {"brand": None, "model": None, "year": "", "mileage": "", "transmission": None,
              "fuelType": None, "engineSize": "", "mpg": "", "tax": ""}

# Untuk tombol "Coba contoh": mobil yang sama dengan CONTOH_MOBIL di tentang.py, supaya harganya sama dengan panduan
CONTOH = {"brand": "volkswagen", "model": "Golf", "year": "2019", "mileage": "20000", "transmission": "Manual",
          "fuelType": "Petrol", "engineSize": "2,0", "mpg": "36,2", "tax": "145"}

# Formulir dibagi tiga langkah supaya tidak terlalu banyak isian sekaligus
LANGKAH = [("Mobil", "Mobil apa yang mau ditaksir?", "Kalau tipe mobilmu tidak ada di daftar, belum bisa ditaksir."),
           ("Mesin", "Seperti apa mesinnya?", "Isi sesuai mobilmu, semuanya wajib."),
           ("Pemakaian", "Sudah dipakai sejauh apa?", "Angka abu-abu di dalam kotak hanya contoh.")]
NAMA_UBAH = ["mobil", "mesin", "pemakaian"]  # tombol di layar hasil, satu per langkah

# Logo tiap merek (sumber: logo_merek/SUMBER.md). Tombol Streamlit tidak bisa berisi gambar, jadi logo dipasang
# lewat CSS sebagai mask: bentuknya dari berkas, warnanya mengikuti warna tulisan tombol.
CSS_LOGO = "".join(f'.st-key-merek_{merek} button::before {{ --logo: url("{gambar(f"logo_merek/{merek}.svg")}"); }}'
                   for merek in MEREK)


# ---------- Kartu mobil ----------

def kartu_mobil(mobil, bawah, bergerak, kelas=""):
    """Mobil di studio dengan nama besar. Bagian bawahnya berisi data (formulir) atau harga (hasil)."""
    merek, tipe = mobil["brand"], mobil["model"]
    pilihan = pilih_foto(merek, tipe)
    if pilihan == SILUET:
        keterangan = "Foto tipe ini belum ada"
    else:
        keterangan = f"Foto contoh: {FOTO[pilihan][0]}"
        if tipe:
            keterangan += ", bukan mobilmu"
    atas = MEREK[merek] if tipe else "Tipe belum dipilih" if merek else "Merek belum dipilih"
    tahun = baca_bulat(str(mobil["year"]))  # di formulir masih teks ketikan
    return (f'<div class="studio {kelas}" style="background-image:url({gambar("gambar/studio.svg")})">'
            f'<div class="nama"><span>{atas}</span><h2>{html.escape(tipe or MEREK.get(merek, "Mobilmu"))}</h2>'
            f'<span>{tahun or "Tahun belum diisi"}</span></div>'
            f'{foto_mobil(pilihan, "masuk" if bergerak else "")}'
            f'<small>{keterangan}</small>{bawah}</div>')


def daftar_langkah(langkah):
    nama = "".join(f'<li class="{"kini" if n == langkah else "lewat" if n < langkah else ""}"'
                   f'{" aria-current=step" if n == langkah else ""}>{ikon("check") if n < langkah else ""}{isi[0]}</li>'
                   for n, isi in enumerate(LANGKAH, 1))
    return f'<ol class="langkah">{nama}</ol>'


# ---------- Formulir ----------

# Kotak angka. Teksnya dibaca sendiri, bukan oleh st.number_input: kotak itu membaca "30.000" sebagai 30
# dan diam-diam memakai angka lama kalau yang baru di luar batas.
tahun_awal, tahun_akhir = (int(x) for x in batas["year"])
mil_awal, mil_akhir = (angka_id(x) for x in batas["mileage"])
mpg_awal, mpg_akhir = (angka_id(x, 1).removesuffix(",0") for x in batas["mpg"])
pajak_awal, pajak_akhir = (angka_id(x) for x in batas["tax"])
ANGKA = {  # kotak: (cara membaca, pesan kalau kosong, kalau bukan angka, kalau di luar batas)
    "year": (baca_bulat, "Isi tahun mobil dulu, misalnya 2019.", "Tahun harus angka, misalnya 2019.",
             f"Tahun harus {tahun_awal} sampai {tahun_akhir}."),
    "engineSize": (baca_desimal, "Isi ukuran mesin dulu, misalnya 1,5.", "Ukuran mesin harus angka, misalnya 1,5.",
                   f"Isi dalam liter, paling besar {angka_id(batas['engineSize'][1], 1)}. Misalnya 1,5, bukan 1500."),
    "mileage": (baca_bulat, "Isi jarak tempuh dulu, misalnya 30000.", "Jarak cukup angka saja, misalnya 30000.",
                f"Jarak harus {mil_awal} sampai {mil_akhir} mil."),
    "mpg": (baca_desimal, "Isi irit BBM dulu.", "Irit BBM harus angka, misalnya 47,1.", f"Irit BBM harus {mpg_awal} sampai {mpg_akhir} mpg."),
    "tax": (baca_bulat, "Isi pajak jalan dulu.", "Pajak harus angka, misalnya 145.", f"Pajak harus £{pajak_awal} sampai £{pajak_akhir}."),
}
KOTAK = {1: ["year"], 2: ["engineSize"], 3: ["mileage", "mpg", "tax"]}  # kotak angka di tiap langkah


def salah_angka(nama, teks):
    baca, kosong, bukan_angka, di_luar = ANGKA[nama]
    if not teks.strip():
        return kosong
    angka = baca(teks)
    if angka is None:
        return bukan_angka
    bawah, atas = batas[nama]
    return None if bawah <= angka <= atas else di_luar


# Awal tulisan label tiap kotak, dipakai CSS untuk menemukan kotak yang salah
LABEL = {"model": "Tipe", "year": "Tahun", "engineSize": "Ukuran mesin", "mileage": "Jarak", "mpg": "Irit", "tax": "Pajak",
         "fuelType": "Bahan bakar", "transmission": "Transmisi"}


def tandai(nama):
    """Kotak yang salah diberi bingkai merah. Tandanya hilang sendiri begitu isiannya diubah."""
    if nama == "brand":
        kotak = ".st-key-pilih_merek button"
    elif nama in ("fuelType", "transmission"):
        kotak = f'[data-testid="stButtonGroup"]:has([aria-label^="{LABEL[nama]}"]) button'
    else:
        kotak = (f'[data-testid="stTextInputRootElement"]:has(input[aria-label^="{LABEL[nama]}"]), '
                 f'[data-testid="stSelectbox"]:has(input[aria-label^="{LABEL[nama]}"]) [role="group"]')
    st.html(f"<style>:is({kotak}) {{ border-color: var(--merah); }}</style>")


def salah_isi(isian, langkah):
    """(kotak, pesan) untuk isian di langkah ini yang belum bisa dipakai, atau None. Urutannya sama dengan urutan kotak."""
    if langkah == 1:
        if not isian["brand"]:
            return "brand", "Pilih merek mobilnya dulu."
        if not isian["model"]:
            return "model", "Pilih tipe mobilnya dulu."
    for nama in KOTAK[langkah]:
        pesan = salah_angka(nama, isian[nama])
        if pesan:
            return nama, pesan
    if langkah == 2:
        if baca_desimal(isian["engineSize"]) == 0 and not (isian["brand"] == "bmw" and isian["model"] == "i3"):
            return "engineSize", "Mesin 0 liter hanya untuk BMW i3."
        if not isian["fuelType"]:
            return "fuelType", "Pilih bahan bakarnya dulu."
        if not isian["transmission"]:
            return "transmission", "Pilih transmisinya dulu."
    return None


def lazim_untuk(isian):
    """(mpg, pajak) lazim untuk mobil ini. Tahun dan mesinnya harus sudah lolos pemeriksaan."""
    return angka_lazim(lazim, {**isian, "year": baca_bulat(isian["year"]), "engineSize": baca_desimal(isian["engineSize"])})


def jadi_angka(isian):
    """Isian yang sudah lolos pemeriksaan menjadi mobil siap ditaksir."""
    mobil = {**isian, "year": baca_bulat(isian["year"]), "engineSize": baca_desimal(isian["engineSize"])}
    mobil["mileage"] = baca_bulat(isian["mileage"])
    mobil["mpg"] = baca_desimal(isian["mpg"])
    mobil["tax"] = baca_bulat(isian["tax"])
    return mobil


def kotak_angka(label, teks, wadah=st, **lainnya):
    # autocomplete off: supaya browser tidak menyodorkan isian dari formulir lain
    return wadah.text_input(label, teks, autocomplete="off", **lainnya).strip()


def ke_atas():
    """Hasil, dan formulir setelah hasil, dibuka dari atas. Tanpa ini Streamlit memakai posisi gulir layar sebelumnya,
    dan harga bisa terpotong. Antar langkah formulir tidak digulir, supaya tombolnya tetap terlihat.
    Di HP, "Ubah mesin" dan "Ubah pemakaian" dibuka di pertanyaannya: dari atas, isiannya tertutup kartu mobil."""
    nomor = st.session_state.get("nomor_layar", 0)  # mengetik tidak mengubah nomor, jadi tidak menggulir
    ke_isian = not st.session_state.get("lihat_hasil") and st.session_state.get("langkah", 1) > 1
    st.html(f"""<span class="ke-atas"></span><script>
        if (window.nomorLayar !== {nomor}) {{
            window.nomorLayar = {nomor};
            const layar = document.querySelector('[data-testid="stMain"]');
            const isian = {str(ke_isian).lower()} && innerWidth <= 640 && document.querySelector(".st-key-isi_formulir");
            layar.scrollTo(0, isian ? layar.scrollTop + isian.getBoundingClientRect().top - 16 : 0);
        }}</script>""", unsafe_allow_javascript=True)


def layar_baru():
    st.session_state["nomor_layar"] = st.session_state.get("nomor_layar", 0) + 1


def pindah(mobil, langkah):
    """Simpan isian dulu, baru pindah langkah: kotak yang tidak digambar dilupakan Streamlit."""
    st.session_state["isian"] = mobil
    st.session_state["mobil_masuk"] = True  # mobil melaju masuk sekali
    st.session_state["langkah"] = langkah
    st.rerun()


def coba_contoh():
    """Isi semua kotak dengan mobil contoh dan langsung tampilkan hasilnya."""
    st.session_state.update(isian=CONTOH, lihat_hasil=True, langkah=1, mobil_masuk=True)
    layar_baru()


def pilih_merek(merek):
    """Simpan merek yang diklik. Ganti merek: tipe dikosongkan, supaya tipe yang salah tidak lolos."""
    isian = st.session_state.get("isian", ISIAN_AWAL)
    tipe = isian["model"] if isian["brand"] == merek else None
    st.session_state["isian"] = {**isian, "brand": merek, "model": tipe}


def kartu_merek(terpilih):
    """Merek dipilih lewat kartu berlogo. Kartu terpilih memakai jenis tombol "primary"."""
    st.html('<p class="label">Merek</p>')
    with st.container(key="pilih_merek"):
        for merek, nama in MEREK.items():
            st.button(nama, key=f"merek_{merek}", width="stretch", on_click=pilih_merek, args=(merek,),
                      type="primary" if merek == terpilih else "secondary")


def isian_langkah(isian, langkah):
    """Gambar kotak isian untuk satu langkah, kembalikan nilainya."""
    if langkah == 1:
        merek = isian["brand"]
        kartu_merek(merek)
        daftar_tipe = list(saved["models_per_brand"].get(merek, []))
        kiri, kanan = st.columns(2)
        tipe = kiri.selectbox("Tipe", daftar_tipe,
                              index=daftar_tipe.index(isian["model"]) if isian["model"] in daftar_tipe else None,
                              placeholder="Pilih tipe" if merek else "Pilih merek dulu", disabled=not merek)
        tahun = kotak_angka("Tahun mobil", isian["year"], kanan, placeholder="cth. 2019", type="phone")
        return {"brand": merek, "model": tipe, "year": tahun}
    if langkah == 2:
        mesin = kotak_angka("Ukuran mesin (liter)", isian["engineSize"], placeholder="cth. 1,5")
        bahan_bakar = st.pills("Bahan bakar", list(BAHAN_BAKAR), default=isian["fuelType"], format_func=BAHAN_BAKAR.get)
        transmisi = st.pills("Transmisi", list(TRANSMISI), default=isian["transmission"], format_func=TRANSMISI.get)
        return {"engineSize": mesin, "fuelType": bahan_bakar, "transmission": transmisi}
    lazim_mpg, lazim_pajak = lazim_untuk(isian)
    jarak = kotak_angka("Jarak tempuh (mil, bukan km)", isian["mileage"], placeholder="cth. 30000", type="phone")
    mil = baca_bulat(jarak)
    st.html('<p class="bantu">' + ("1 mil sekitar 1,6 km." if mil is None else
                                   f"Setara {angka_id(mil * 1.609344)} km.") + "</p>")
    kiri, kanan = st.columns(2)
    # Angka biasa mobil ini hanya jadi contoh di dalam kotak, tidak pernah mengisi sendiri
    mpg = kotak_angka("Irit BBM (mpg)", isian["mpg"], kiri, placeholder=f"cth. {angka_id(lazim_mpg, 1)}",
                      help="Mil per galon Inggris. Makin besar, makin irit.")
    pajak = kotak_angka("Pajak jalan (£ per tahun)", isian["tax"], kanan, placeholder=f"cth. {lazim_pajak}",
                        type="phone")
    return {"mileage": jarak, "mpg": mpg, "tax": pajak}


def data_singkat(mobil):
    belum = "Belum diisi"
    liter, mil = baca_desimal(mobil["engineSize"]), baca_bulat(mobil["mileage"])
    mesin = " ".join(x for x in (None if liter is None else f"{angka_id(liter, 1)} L",
                                 BAHAN_BAKAR.get(mobil["fuelType"])) if x)
    return kotak_data([("local_gas_station", "Mesin", mesin or belum),
                       ("settings", "Transmisi", TRANSMISI.get(mobil["transmission"], belum)),
                       ("speed", "Jarak", belum if mil is None else f"{angka_id(mil)} mil")])


def formulir(isian):
    langkah = st.session_state.get("langkah", 1)
    _, tanya, keterangan = LANGKAH[langkah - 1]
    st.html(f'<div class="kepala"><h1>Berapa harga wajar mobil bekas ini?</h1>{daftar_langkah(langkah)}</div>')
    kartu, isi = st.columns([5, 6], gap="medium")

    with isi, st.container(key="isi_formulir"):
        st.html(f'<div class="tanya"><h2>{tanya}</h2><p>{keterangan}</p></div>')
        mobil = {**isian, **isian_langkah(isian, langkah)}
        # Tempatnya disediakan (style.css), supaya tombol tidak terdorong ke balik menu di HP saat pesan muncul
        with st.container(key="pesan"):
            pesan = st.empty()
        # Baris mendatar supaya kedua tombol tetap bersebelahan di HP
        with st.container(horizontal=True, key="tombol"):
            mundur = langkah > 1 and st.button("Sebelumnya", width="stretch")
            # Hanya selama formulir masih kosong, supaya isian pengguna tidak tertimpa
            if not any(mobil.values()):
                st.button("Coba contoh", width="stretch", on_click=coba_contoh)
            maju = st.button("Selanjutnya" if langkah < 3 else "Taksir harga", type="primary", width="stretch",
                             icon=":material/arrow_forward:" if langkah < 3 else None, icon_position="right")

    # Kartu mobil digambar setelah kotak isian supaya memuat isian terbaru
    # Mobil melaju masuk setelah pindah langkah, atau saat gambarnya berganti
    pilihan = pilih_foto(mobil["brand"], mobil["model"])
    bergerak = st.session_state.pop("mobil_masuk", False) or st.session_state.get("gambar", pilihan) != pilihan
    st.session_state["gambar"] = pilihan
    # Kelas "awal" hanya dipakai di HP (style.css): kartunya dipendekkan supaya pilihan merek langsung terlihat
    kelas = "awal" if langkah == 1 else ""
    with kartu, st.container(key="kartu_mobil"):
        st.html(kartu_mobil(mobil, f'<div class="data-singkat">{data_singkat(mobil)}</div>', bergerak, kelas))

    if mundur:
        pindah(mobil, langkah - 1)
    if maju:
        # Isian diperiksa di langkah tempat kotaknya berada
        keliru = salah_isi(mobil, langkah)
        if keliru:
            nama, teks = keliru
            pesan.error(teks)
            tandai(nama)
        elif langkah < 3:
            pindah(mobil, langkah + 1)
        else:
            st.session_state["lihat_hasil"] = True
            layar_baru()
            pindah(mobil, 1)


# ---------- Hasil ----------

def kembali_ke_formulir(langkah, kosongkan=False):
    st.session_state["lihat_hasil"] = False
    st.session_state["langkah"] = langkah
    layar_baru()
    if kosongkan:
        st.session_state.pop("isian", None)


def peringatan(mobil, sulit, kombinasi_ada, tahun_ada, jarang):
    """(isi kotak merah atau "", peluang harga asli masuk kisaran atau None kalau tidak boleh dijanjikan)."""
    # Spasi tak terputus supaya "3 dari 4" tidak terbelah dua baris
    peluang = (PELUANG_SULIT if sulit else PELUANG_BIASA).replace(" dari ", "\u00a0dari\u00a0")
    # "8 dari 10" tidak berlaku untuk mobil yang belum ada atau hanya sedikit di data, jadi tidak ditulis
    ada = kombinasi_ada and tahun_ada
    nama = f'{mobil["model"]} {angka_id(mobil["engineSize"], 1)}\u00a0L'
    bahan = "bahan bakar lainnya" if mobil["fuelType"] == "Other" else BAHAN_BAKAR[mobil["fuelType"]].lower()
    tahun = f'{MEREK[mobil["brand"]]} {mobil["model"]} tahun\u00a0{mobil["year"]}'
    # Kalau tahunnya juga belum ada, disebut sekalian: pengguna tidak mendapat kejutan setelah membetulkan mesin
    lengkap = f'{MEREK[mobil["brand"]]} {nama} {bahan}' + ("" if tahun_ada else f' tahun\u00a0{mobil["year"]}')
    # Pilihannya tidak dibatasi: data iklan bukan daftar lengkap mobil yang pernah dibuat
    pesan = ""
    kasar = "Jadi angka ini masih perkiraan kasar. Bandingkan dengan iklan mobil serupa."
    if not ada and sulit:
        # Dua alasan digabung jadi satu pesan: dua paragraf membuat kotak merah terlalu tinggi di HP
        if kombinasi_ada:
            judul = f"Belum ada iklan {tahun} di data kami."
        elif tahun_ada:
            judul = f"{nama} {bahan} belum ada di data kami."
        else:
            judul = f"Belum ada iklan {lengkap} di data kami."
        pesan = f"<strong>{judul}</strong>Jadi angka ini hanya perkiraan kasar, apalagi untuk mobil tua atau murah."
    elif not kombinasi_ada:
        pesan = f"<strong>Belum ada iklan {lengkap} di data kami.</strong>{kasar}"
    elif not tahun_ada:
        pesan = f"<strong>Belum ada iklan {tahun} di data kami.</strong>{kasar}"
    elif jarang:
        judul = f'Iklan {MEREK[mobil["brand"]]} {mobil["model"]} hanya sedikit di data kami.'
        lanjut = "Jadi angka ini hanya perkiraan kasar, apalagi untuk mobil tua atau murah." if sulit else kasar
        pesan = f"<strong>{judul}</strong>{lanjut}"
    elif sulit:
        pesan = '<strong>Mobil tua atau murah lebih sulit ditaksir.</strong>Bandingkan dengan iklan mobil serupa.'
    return pesan, peluang if ada and not jarang else None


def hasil(mobil):
    # Di atas kartu supaya terlihat tanpa menggulir
    with st.container(horizontal=True, key="ubah"):
        for nomor, nama in enumerate(NAMA_UBAH, start=1):
            st.button(f"Ubah {nama}", width="stretch", on_click=kembali_ke_formulir, args=(nomor,))

    kombinasi_ada, tahun_ada = ada_di_data(lazim, mobil), tahun_di_data(rentang, mobil)
    jarang = (mobil["brand"], mobil["model"]) in jarang_tersimpan()
    dikenal = kombinasi_ada and tahun_ada and not jarang
    harga, rendah, tinggi, sulit = taksir(saved, mobil, dikenal)
    pesan, peluang = peringatan(mobil, sulit, kombinasi_ada, tahun_ada, jarang)

    uraian = pesan or f'<strong>Harga {peluang} mobil berada di kisaran ini</strong>Kondisi mobil tidak ikut dihitung.'
    kotak = (f'<div class="yakin{" awas" if pesan else ""}">{ikon("warning" if pesan else "verified_user")}'
             f'<div>{uraian}</div></div>')
    # Tanpa kotak merah, kalimat ini sudah menjadi judul kotaknya
    janji = f"Harga {peluang} mobil berada di kisaran ini. " if peluang and pesan else ""

    kartu, isi = st.columns([6, 5], gap="medium")
    with kartu, st.container(key="kartu_hasil"):
        # Peringatan menempel di bawah kisaran harga supaya terlihat tanpa menggulir, juga di HP
        bawah = kartu_harga(harga, rendah, tinggi) + (kotak if pesan else "")
        st.html(f'<h1 class="tersembunyi">Hasil taksiran</h1>'
                + kartu_mobil(mobil, bawah, st.session_state.pop("mobil_masuk", False)))

    with isi, st.container(key="isi_hasil"):
        st.html(("" if pesan else kotak) + f'<p class="bantu">{janji}Ini harga iklan di Inggris tahun 2020.</p>'
                '<h2 class="judul">Data yang dipakai</h2><div class="petak">' + kotak_data([
                    ("calendar_month", "Tahun", mobil["year"]),
                    ("speed", "Jarak tempuh", f"{angka_id(mobil['mileage'])} mil"),
                    ("bolt", "Mesin", f"{angka_id(mobil['engineSize'], 1)} L"),
                    ("local_gas_station", "Bahan bakar", BAHAN_BAKAR[mobil["fuelType"]]),
                    ("settings", "Transmisi", TRANSMISI[mobil["transmission"]]),
                    ("eco", "Irit BBM", f"{angka_id(mobil['mpg'], 1)} mpg"),
                    ("receipt_long", "Pajak jalan", f"£{angka_id(mobil['tax'])} per tahun")]) + '</div>')
        with st.container(horizontal=True, key="tombol"):
            st.button("Taksir mobil lain", type="primary", width="stretch", on_click=kembali_ke_formulir,
                      args=(1, True))


# Halaman punya dua keadaan: formulir, atau hasil yang menggantikannya
st.html(f"<style>{CSS_LOGO}</style>")
if st.session_state.get("lihat_hasil"):
    hasil(jadi_angka(st.session_state["isian"]))
else:
    formulir(st.session_state.get("isian", ISIAN_AWAL))
ke_atas()
