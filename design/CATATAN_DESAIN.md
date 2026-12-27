# Catatan desain Taksira

Baca ini **sebelum mengubah tampilan**, supaya perbaikan lama tidak ikut rusak. Isinya hanya keadaan yang harus tetap benar.
Rincian tiap perubahan ada di riwayat Git.

Kalau ada keputusan baru yang mengubah salah satu baris di bawah, perbarui barisnya, jangan ditambah di bawahnya.

## Gaya dasar
- Latar abu terang, kartu putih. **Hitam** untuk pilihan aktif, **merah** untuk tombol utama, ikon, dan kisaran harga.
- Pilihan aktif tidak diberi garis atau secercak warna.
- Di grafik, merah berarti "kurang pasti". Batang hitam menandai poin utama: model terbaik, dan batang terpanjang di Temuan.
- Teks di layar pendek dan memakai bahasa sehari-hari.
- Warna dasar dan huruf ada di `.streamlit/config.toml`, sisanya di `style.css`.

## Yang harus tetap benar

### Semua layar
- Hasil dibuka dari atas. Antar langkah formulir sengaja tidak digulir, supaya tombolnya tetap terlihat.
- Bingkai merah hanya di kotak yang salah isi, termasuk kotak Tipe. Kotak yang sedang diisi berbingkai hitam.
- Tempat pesan salah sudah disediakan, jadi pesan satu baris tidak menggeser tombol.
- Untuk mobil biasa, kotak kisaran langsung menyebut "8 dari 10". Mobil yang diberi peringatan memakai kalimatnya sendiri.
- Di langkah pertama, setelah merek dipilih dan sebelum tipe dipilih, "Volkswagen" di kartu mobil tetap satu baris.
- Tipe tanpa foto memakai siluet dengan keterangan "Foto tipe ini belum ada", tidak meminjam foto tipe lain.
- Nama pembuat foto selalu tampil di Tentang Taksira (syarat lisensi). Daftar fotonya dilipat.
- Tombol "Coba contoh" hanya muncul selama formulir masih kosong, supaya isian pengguna tidak tertimpa. Mobilnya sama dengan contoh di "Cara membaca hasil", jadi harganya harus sama juga.
- Kalau tipe yang diketik tidak ada, tulisan di daftar Tipe "Tipe ini tidak ada di daftar", bukan "No results".
- Tombol yang muncul saat Tab pertama ditekan bertuliskan "Langsung ke isi", bukan "Skip to main content".
- Panah hanya di tombol "Selanjutnya".
- Judul tab mengikuti halaman.
- Iklan Streamlit "Help agents write better apps" disembunyikan.
- Baris bacaan di Tentang paling panjang sekitar 80 huruf.
- Di "Cara membaca hasil", tiap potongan kartu dan artinya berada dalam satu kotak, dikelompokkan jadi Harga, Kotak merah, dan Data yang dipakai. Hal yang berlaku untuk semua kotak merah ditulis sekali di pengantarnya.

### HP (lebar sampai 640 piksel)
- Menu melayang di bawah dan tidak tembus pandang. Jaraknya 54 piksel dari tepi bawah, supaya tidak tertutup lencana Streamlit Cloud.
- Kartu isian paling pendek 470 piksel. Tanpa itu, halaman sempat memendek saat isian langkah berikutnya dimuat dari server, lalu layar melompat ke atas dan tombolnya hilang dari layar.
- Di langkah pertama, kartu mobil di atas dan pendek, jadi pilihan merek langsung terlihat.
- "Ubah mesin" dan "Ubah pemakaian" dibuka di pertanyaannya, bukan di atas halaman.
- Mulai lebar 375, bahan bakar dan transmisi masing-masing satu baris.
- Ketiga tab Tentang muat dan tulisannya satu baris mulai lebar 320, spanduknya pendek, dan kartu angkanya sebaris.
- Di lebar 320: "Volkswagen" satu baris, "Sebelumnya" dan "Selanjutnya" utuh.

### HP miring dan tablet tegak (641 sampai 960 piksel)
- Logo di atas nama merek, kisaran di bawah harga, data yang dipakai dua kolom.
- Menu tidak menimpa nama "Taksira".
- Di hasil, foto tidak menutupi tulisan tahun.
- Nama tipe yang panjang tidak patah di tengah kata.
- Nama model di atas batangnya, dan "Pilih merek dulu" tidak terpotong.

### Laptop
- Di 1366×633, tombol formulir dan harga terlihat tanpa menggulir. Peringatan di bawah harga juga utuh.
- Di 1093×506 (laptop kecil, tampilan diperbesar 125%), harga terlihat dan "20.000 mil" sebaris.
- Garis lantai berada di atas keterangan foto, tidak menembusnya: di hasil dan di ketiga langkah formulir, pada layar pendek (1366×633) maupun besar (1366×768 dan 1920×950).

## Sengaja tidak dikerjakan
- **Enter untuk lanjut ke langkah berikutnya:** butuh JavaScript yang bergantung pada susunan bawaan Streamlit.
- **Penanda bahasa Indonesia dan "terpilih" untuk pembaca layar:** butuh JavaScript tambahan.
- **Peringatan di 1093×506** masih perlu digulir, tetapi harganya terlihat.
- **Huruf diperbesar 130% di laptop:** "Volkswagen" sedikit keluar dari kartunya.
- **Kata "description" di menu sebelum huruf ikon selesai dimuat:** hanya sekitar 2 detik di internet lambat. Membatasi lebarnya malah menyisakan potongan kata.
- **Keterangan foto di hasil menimpa gambar langit di HP tinggi (misalnya 390×844):** sengaja tetap satu baris di tengah.
- **Latar daftar Tipe putih:** sengaja tetap abu-abu.

## Mudah rusak
- Setelah memperbarui Streamlit, cek ulang bingkai kotak Tipe, daftar Tipe (juga saat tipenya tidak ditemukan), tombol "Langsung ke isi", dan iklan Streamlit. Semuanya bergantung pada nama bagian bawaan Streamlit (`[role="group"]`, `stSelectboxVirtualDropdown`, `stSkipToContent`, dan `stSkillsNudge`).
- Urutan aturan di `style.css` penting: aturan untuk layar sempit ditulis setelah aturan umum.
- Uji dengan perintah biasa dari `README.md`. Mode `headless` menyembunyikan iklan Streamlit, jadi masalahnya tidak terlihat.

## Cara mengecek setelah mengubah tampilan
1. Buka di lebar 320, 375, 667 (miring), 768, 1093, dan 1366 piksel, lalu di HP tinggi 390×844 dan jendela besar 1920×950.
2. Taksir Volkswagen Golf 2019, 1,5 L, bensin, manual, 20.000 mil, 47,1 mpg, pajak £145. Hasilnya harus **£15.900**, kisaran £14.300 sampai £17.500.
3. Taksir mobil bernama panjang dengan peringatan: Ford Grand Tourneo Connect 2010.
4. Taksir mobil tanpa foto: Audi R8.
5. Pilih merek Volkswagen saja, tanpa tipe, lalu lihat namanya di kartu mobil.
6. Tekan "Selanjutnya" dengan kotak kosong, lalu lihat pesan dan bingkai merahnya.
