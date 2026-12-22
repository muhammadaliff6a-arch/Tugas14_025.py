"""Fungsi CRUD (Create, Read, Update, Delete) data peminjaman buku."""
try:
    # Mendukung eksekusi sebagai package (mis. `python -m tugas14.main`).
    from .utils import (HEADER, buat_data, cetak_tabel, format_rupiah,
                        hitung_ringkasan, input_lama_pinjam, input_teks,
                        konfirmasi, muat_data, simpan_data, susun_baris)
except ImportError:
    # Mendukung eksekusi langsung dari folder tugas14 (`python crud.py`).
    from utils import (HEADER, buat_data, cetak_tabel, format_rupiah,  # type: ignore[import-not-found]
                       hitung_ringkasan, input_lama_pinjam, input_teks,
                       konfirmasi, muat_data, simpan_data, susun_baris)


# Menampilkan daftar No & Kode Buku, lalu mengembalikan indeks data yang dipilih
def pilih_data(daftar_peminjaman, aksi):
    daftar_baris = [[nomor, data["kode_buku"]]
                    for nomor, data in enumerate(daftar_peminjaman, start=1)]
    cetak_tabel(["No", "Kode Buku"], daftar_baris)

    try:
        nomor_dipilih = int(input(f"Pilih No data yang akan {aksi}: "))
    except ValueError:
        print("Error: No harus berupa angka.")
        return None

    if not 1 <= nomor_dipilih <= len(daftar_peminjaman):
        print("No data tidak ditemukan.")
        return None
    return nomor_dipilih - 1


# CREATE: menambah satu atau beberapa peminjaman sampai diketik "selesai"
def tambah_peminjaman():
    print("\n--- TAMBAH PEMINJAMAN ---")
    print('Ketik "selesai" pada Kode Buku untuk berhenti.')
    daftar_peminjaman = muat_data()  # data lama tetap dipertahankan

    while True:
        kode_buku = input_teks("\nKode Buku         : ")
        if kode_buku.lower() == "selesai":
            break
        judul_buku = input_teks("Judul Buku        : ")
        peminjam = input_teks("Peminjam          : ")
        lama_pinjam = input_lama_pinjam("Lama Pinjam (hari): ")

        data_baru = buat_data(kode_buku, judul_buku, peminjam, lama_pinjam)
        daftar_peminjaman.append(data_baru)
        simpan_data(daftar_peminjaman)
        print(f"Data tersimpan. Total Biaya: "
              f"{format_rupiah(data_baru['total_biaya'])} | "
              f"Status: {data_baru['status']}")


# READ: menampilkan seluruh data beserta ringkasannya
def lihat_peminjaman():
    print("\n--- DATA PEMINJAMAN BUKU ---")
    daftar_peminjaman = muat_data()
    if not daftar_peminjaman:
        print("Belum ada data peminjaman. Silakan tambah data lewat menu 1.")
        return

    daftar_baris = susun_baris(daftar_peminjaman)
    for baris in daftar_baris:
        baris[5] = format_rupiah(baris[5])  # kolom Total Biaya
    cetak_tabel(HEADER, daftar_baris)

    total_biaya, rata_rata, jumlah_terlambat = hitung_ringkasan(daftar_peminjaman)
    print(f"Total Biaya Peminjaman      : {format_rupiah(total_biaya)}")
    print(f"Rata-rata Lama Pinjam       : {rata_rata:.2f} hari")
    print(f"Jumlah Peminjaman Terlambat : {jumlah_terlambat}")


# UPDATE: mengubah satu data; ENTER berarti field tidak diubah
def ubah_peminjaman():
    print("\n--- UBAH DATA PEMINJAMAN ---")
    daftar_peminjaman = muat_data()
    if not daftar_peminjaman:
        print("Belum ada data yang bisa diubah.")
        return

    indeks = pilih_data(daftar_peminjaman, "diubah")
    if indeks is None:
        return

    data_lama = daftar_peminjaman[indeks]
    print("Tekan ENTER jika field tidak ingin diubah.")
    kode_buku = (input(f"Kode Buku [{data_lama['kode_buku']}]: ").strip()
                 or data_lama["kode_buku"])
    judul_buku = (input(f"Judul Buku [{data_lama['judul_buku']}]: ").strip()
                  or data_lama["judul_buku"])
    peminjam = (input(f"Peminjam [{data_lama['peminjam']}]: ").strip()
                or data_lama["peminjam"])
    lama_pinjam = input_lama_pinjam(
        f"Lama Pinjam [{data_lama['lama_pinjam']}]: ", data_lama["lama_pinjam"])

    if not konfirmasi("Simpan perubahan?"):
        print("Perubahan dibatalkan.")
        return

    # Total Biaya dan Status dihitung ulang oleh buat_data
    daftar_peminjaman[indeks] = buat_data(kode_buku, judul_buku,
                                          peminjam, lama_pinjam)
    simpan_data(daftar_peminjaman)
    print("Data berhasil diubah.")


# DELETE: menghapus satu data, lalu No dan ringkasan ditulis ulang
def hapus_peminjaman():
    print("\n--- HAPUS DATA PEMINJAMAN ---")
    daftar_peminjaman = muat_data()
    if not daftar_peminjaman:
        print("Belum ada data yang bisa dihapus.")
        return

    indeks = pilih_data(daftar_peminjaman, "dihapus")
    if indeks is None:
        return

    data = daftar_peminjaman[indeks]
    if not konfirmasi(f"Yakin hapus {data['kode_buku']} - {data['judul_buku']}?"):
        print("Penghapusan dibatalkan.")
        return

    daftar_peminjaman.pop(indeks)    # data di bawahnya otomatis naik
    simpan_data(daftar_peminjaman)   # No diurutkan ulang saat disimpan
    print("Data berhasil dihapus.")