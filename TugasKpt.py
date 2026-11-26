import os
import re
from collections import Counter
from multiprocessing import Pool

# Pola untuk membaca file log server
POLA = re.compile(
    rb'(\S+) (\S+) (\S+) \[.*?\] "\S+ (\S+) \S+" (\d{3})'
)


# KODE 1 - BAGI FILE DAN TAHAP MAP
def potong_file(nama_file, k):
    ukuran = os.path.getsize(nama_file)
    return [
        (nama_file, i * ukuran // k, (i + 1) * ukuran // k)
        for i in range(k)
    ]


def analisis_potongan(argumen):
    nama_file, awal, akhir = argumen
    status, endpoint = Counter(), Counter()

    with open(nama_file, "rb") as f:
        if awal > 0:
            f.seek(awal - 1)
            f.readline()

        while f.tell() < akhir:
            baris = f.readline()
            if not baris:
                break

            m = POLA.match(baris)
            if m:
                status[m.group(5).decode("utf-8", errors="replace")] += 1
                endpoint[m.group(4).decode("utf-8", errors="replace")] += 1

    return status, endpoint


# KODE 2 - REDUCE
def gabung(hasil_list):
    status, endpoint = Counter(), Counter()

    for s, e in hasil_list:
        status.update(s)
        endpoint.update(e)

    return status, endpoint


# MEMBUAT FILE LOG CONTOH
def buat_log_contoh(nama_file):
    contoh = [
        '127.0.0.1 - - [26/Nov/2026:10:00:00 +0800] "GET /index.html HTTP/1.1" 200 1024',
        '127.0.0.2 - - [26/Nov/2026:10:01:00 +0800] "GET /login HTTP/1.1" 200 512',
        '127.0.0.3 - - [26/Nov/2026:10:02:00 +0800] "POST /login HTTP/1.1" 302 128',
        '127.0.0.4 - - [26/Nov/2026:10:03:00 +0800] "GET /produk HTTP/1.1" 404 256',
        '127.0.0.5 - - [26/Nov/2026:10:04:00 +0800] "GET /index.html HTTP/1.1" 200 1024',
        '127.0.0.6 - - [26/Nov/2026:10:05:00 +0800] "GET /produk HTTP/1.1" 500 256'
    ]

    with open(nama_file, "w", encoding="utf-8") as f:
        f.write("\n".join(contoh) + "\n")


# PROGRAM UTAMA
def main():
    nama_file = "access.log"
    k = 4

    if not os.path.exists(nama_file):
        buat_log_contoh(nama_file)
        print("File access.log belum ada. Data contoh dibuat terlebih dahulu.\n")

    tugas = potong_file(nama_file, k)

    # EKSEKUSI PARALEL
    with Pool(k) as pool:
        hasil_list = pool.map(analisis_potongan, tugas)

    # MENGGABUNGKAN HASIL
    status, endpoint = gabung(hasil_list)

    print("=== HASIL ANALISIS LOG SERVER ===")
    print("Jumlah bagian yang diproses:", k)

    print("\nJumlah berdasarkan status HTTP:")
    for kode, jumlah in sorted(status.items()):
        print(f"Status {kode}: {jumlah} kali")

    print("\nJumlah berdasarkan endpoint:")
    for alamat, jumlah in sorted(endpoint.items()):
        print(f"{alamat}: {jumlah} kali")


if __name__ == "__main__":
    main()
