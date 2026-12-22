"""Program utama: hanya menampilkan menu dan memanggil fungsi."""
from crud import (hapus_peminjaman, lihat_peminjaman, tambah_peminjaman,
                  ubah_peminjaman)
from utils import tampilkan_menu


# Menjalankan menu utama sampai pengguna memilih Keluar
def main():
    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu [1-5]: ").strip()

        if pilihan == "1":
            tambah_peminjaman()
        elif pilihan == "2":
            lihat_peminjaman()
        elif pilihan == "3":
            ubah_peminjaman()
        elif pilihan == "4":
            hapus_peminjaman()
        elif pilihan == "5":
            print("Terima kasih. Program selesai.")
            break
        else:
            print("Pilihan tidak valid! Masukkan angka 1-5.")


if __name__ == "__main__":
    main()
