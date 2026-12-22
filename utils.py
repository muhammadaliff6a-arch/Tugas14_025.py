"""Fungsi bantu: perhitungan, file Excel, input, dan tampilan terminal."""
import os

from openpyxl import Workbook, load_workbook  # type: ignore
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side  # type: ignore

NAMA_FILE = "peminjaman_buku.xlsx"
TARIF_PER_HARI = 2000
BATAS_HARI = 7
HEADER = ["No", "Kode Buku", "Judul Buku", "Peminjam",
          "Lama Pinjam", "Total Biaya", "Status"]
LEBAR_KOLOM = {"A": 5, "B": 15, "C": 35, "D": 25, "E": 15, "F": 18, "G": 18}
FORMAT_RUPIAH = '"Rp"#,##0'


# ==================== PERHITUNGAN ====================

# Membuat satu data peminjaman; Total Biaya dan Status dihitung otomatis
def buat_data(kode_buku, judul_buku, peminjam, lama_pinjam):
    return {
        "kode_buku": kode_buku,
        "judul_buku": judul_buku,
        "peminjam": peminjam,
        "lama_pinjam": lama_pinjam,
        "total_biaya": lama_pinjam * TARIF_PER_HARI,
        "status": "TERLAMBAT" if lama_pinjam > BATAS_HARI else "TEPAT WAKTU",
    }


# Menghitung total biaya, rata-rata lama pinjam, dan jumlah yang terlambat
def hitung_ringkasan(daftar_peminjaman):
    total_biaya = sum(data["total_biaya"] for data in daftar_peminjaman)
    total_hari = sum(data["lama_pinjam"] for data in daftar_peminjaman)
    rata_rata = total_hari / len(daftar_peminjaman) if daftar_peminjaman else 0
    jumlah_terlambat = sum(data["status"] == "TERLAMBAT"
                           for data in daftar_peminjaman)
    return total_biaya, round(rata_rata, 2), jumlah_terlambat


# Mengubah data menjadi baris tabel; No mengikuti urutan sehingga selalu berurutan
def susun_baris(daftar_peminjaman):
    return [
        [nomor, data["kode_buku"], data["judul_buku"], data["peminjam"],
         data["lama_pinjam"], data["total_biaya"], data["status"]]
        for nomor, data in enumerate(daftar_peminjaman, start=1)
    ]


# ==================== FILE EXCEL ====================

# Membaca data dari Excel; hasilnya list kosong jika file belum ada
def muat_data():
    if not os.path.exists(NAMA_FILE):
        return []

    sheet = load_workbook(NAMA_FILE).active
    daftar_peminjaman = []
    for baris in sheet.iter_rows(min_row=2, max_col=5, values_only=True):
        nomor, kode_buku, judul_buku, peminjam, lama_pinjam = baris
        if nomor is None:  # baris kosong = akhir data, di bawahnya ringkasan
            break
        daftar_peminjaman.append(
            buat_data(kode_buku, judul_buku, peminjam, int(lama_pinjam)))
    return daftar_peminjaman


# Menulis header, data, dan ringkasan ke Excel beserta formatnya
def simpan_data(daftar_peminjaman):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Peminjaman"

    garis = Side(style="thin")
    border_tipis = Border(left=garis, right=garis, top=garis, bottom=garis)

    # Header
    sheet.append(HEADER)
    for sel in sheet[1]:
        sel.font = Font(bold=True, color="0000FF")
        sel.fill = PatternFill(fill_type="solid", start_color="FFFF00")
        sel.alignment = Alignment(horizontal="center", vertical="center")
        sel.border = border_tipis
    sheet.row_dimensions[1].height = 25
    sheet.freeze_panes = "A2"

    # Data
    for baris in susun_baris(daftar_peminjaman):
        sheet.append(baris)
        for sel in sheet[sheet.max_row]:
            sel.border = border_tipis
        sheet.cell(sheet.max_row, 6).number_format = FORMAT_RUPIAH

    # Ringkasan: setelah 1 baris kosong, label di kolom A-E, nilai di kolom F
    total_biaya, rata_rata, jumlah_terlambat = hitung_ringkasan(daftar_peminjaman)
    ringkasan = [
        ("Total Biaya Peminjaman", total_biaya, FORMAT_RUPIAH),
        ("Rata-rata Lama Pinjam", rata_rata, "0.00"),
        ("Jumlah Peminjaman Terlambat", jumlah_terlambat, "0"),
    ]
    baris_awal = len(daftar_peminjaman) + 3  # header + data + 1 baris kosong
    for nomor_baris, (label, nilai, format_angka) in enumerate(ringkasan, baris_awal):
        sheet.cell(nomor_baris, 1, label).font = Font(bold=True)
        sheet.cell(nomor_baris, 6, nilai).number_format = format_angka
        sheet.merge_cells(start_row=nomor_baris, start_column=1,
                          end_row=nomor_baris, end_column=5)
        for nomor_kolom in range(1, 7):
            sheet.cell(nomor_baris, nomor_kolom).border = border_tipis

    for huruf_kolom, lebar in LEBAR_KOLOM.items():
        sheet.column_dimensions[huruf_kolom].width = lebar

    # Jika file sedang dibuka di Excel, minta ditutup lalu coba simpan lagi
    while True:
        try:
            workbook.save(NAMA_FILE)
            break
        except PermissionError:
            input(f"Tutup dulu {NAMA_FILE} di Excel, lalu tekan ENTER...")


# ==================== INPUT ====================

# Meminta teks yang tidak boleh kosong
def input_teks(pesan):
    while True:
        teks = input(pesan).strip()
        if teks:
            return teks
        print("Error: input tidak boleh kosong.")


# Meminta bilangan bulat >= 1; jika nilai_lama diisi, ENTER berarti tidak diubah
def input_lama_pinjam(pesan, nilai_lama=None):
    while True:
        teks = input(pesan).strip()
        if not teks and nilai_lama is not None:
            return nilai_lama
        try:
            lama_pinjam = int(teks)
        except ValueError:
            print("Error: Lama Pinjam harus berupa angka bulat.")
            continue
        if lama_pinjam >= 1:
            return lama_pinjam
        print("Error: Lama Pinjam minimal 1 hari.")


# Meminta konfirmasi y/n; hasilnya True jika pengguna menjawab y
def konfirmasi(pesan):
    while True:
        jawaban = input(f"{pesan} (y/n): ").strip().lower()
        if jawaban in ("y", "n"):
            return jawaban == "y"
        print("Ketik y atau n.")


# ==================== TAMPILAN ====================

# Mengubah angka menjadi format Rupiah, contoh: Rp16.000
def format_rupiah(angka):
    return f"Rp{angka:,}".replace(",", ".")


# Mencetak tabel di terminal dengan border +, -, |
def cetak_tabel(header, daftar_baris):
    lebar_kolom = [max(len(str(isi)) for isi in kolom)
                   for kolom in zip(header, *daftar_baris)]
    garis = "+" + "+".join("-" * (lebar + 2) for lebar in lebar_kolom) + "+"

    print(garis)
    for urutan, baris in enumerate([header] + daftar_baris):
        isi_baris = "|".join(f" {str(isi):<{lebar}} "
                             for isi, lebar in zip(baris, lebar_kolom))
        print(f"|{isi_baris}|")
        if urutan == 0:  # garis pemisah di bawah header
            print(garis)
    print(garis)


# Menampilkan menu utama
def tampilkan_menu():
    garis = "=" * 45
    print("\n" + garis)
    print("   APLIKASI PEMINJAMAN BUKU PERPUSTAKAAN")
    print(garis)
    print("  1. Tambah Peminjaman (Create)")
    print("  2. Lihat Data Peminjaman (Read)")
    print("  3. Ubah Data Peminjaman (Update)")
    print("  4. Hapus Data Peminjaman (Delete)")
    print("  5. Keluar")
    print(garis)