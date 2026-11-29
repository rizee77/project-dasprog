from datetime import date, datetime

FILE_JADWAL = "jadwal.txt"
FILE_TUGAS = "tugas.txt"
PEMISAH = "|"

# Tuple: data konstan yang tidak berubah
HARI = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu")
STATUS = ("Belum", "Selesai")


# ====================================================================
# BAGIAN 1: FUNGSI UMUM (STRING & INPUT)
# ====================================================================

def bersihkan(teks):
    """Hapus spasi berlebih dan karakter pemisah supaya file tidak rusak."""
    teks = teks.strip().replace(PEMISAH, "-")
    return " ".join(teks.split())


def input_teks(pesan, boleh_kosong=False):
    while True:
        nilai = bersihkan(input(pesan))
        if nilai != "" or boleh_kosong:
            return nilai
        print("  [!] Input tidak boleh kosong.")


def input_angka(pesan, minimal, maksimal):
    while True:
        try:
            angka = int(input(pesan))
            if minimal <= angka <= maksimal:
                return angka
            print(f"  [!] Masukkan angka {minimal} - {maksimal}.")
        except ValueError:
            print("  [!] Input harus berupa angka.")


def valid_jam(teks):
    """Cek format HH:MM (24 jam) memakai operasi string."""
    if len(teks) != 5 or teks[2] != ":":
        return False
    jam, menit = teks[:2], teks[3:]
    if not (jam.isdigit() and menit.isdigit()):
        return False
    return 0 <= int(jam) <= 23 and 0 <= int(menit) <= 59


def jam_ke_menit(teks):
    jam, menit = teks.split(":")
    return int(jam) * 60 + int(menit)


def input_jam(pesan):
    while True:
        nilai = input(pesan).strip()
        if valid_jam(nilai):
            return nilai
        print("  [!] Format jam salah. Contoh: 08:00")


def input_hari():
    print("  Hari: " + ", ".join(f"{i + 1}={h}" for i, h in enumerate(HARI)))
    pilihan = input_angka("  Pilih hari (1-7): ", 1, 7)
    return HARI[pilihan - 1]


def valid_tanggal(teks):
    try:
        datetime.strptime(teks, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def input_tanggal(pesan):
    while True:
        nilai = input(pesan).strip()
        if valid_tanggal(nilai):
            return nilai
        print("  [!] Format tanggal salah. Contoh: 2026-12-31")


def tunggu():
    input("\nTekan Enter untuk kembali...")


# ====================================================================
# BAGIAN 2: FILE HANDLING (.txt)
# ====================================================================

def baca_file(nama_file):
    """Baca file txt -> list of list (setiap baris dipecah dengan split)."""
    hasil = []
    try:
        with open(nama_file, "r", encoding="utf-8") as f:
            for baris in f:
                baris = baris.strip()
                if baris != "":
                    hasil.append(baris.split(PEMISAH))
    except FileNotFoundError:
        pass  # file belum ada (pertama kali dijalankan) -> data kosong
    return hasil


def tulis_file(nama_file, baris_data):
    with open(nama_file, "w", encoding="utf-8") as f:
        for item in baris_data:
            f.write(PEMISAH.join(item) + "\n")


def muat_jadwal():
    data = []
    for p in baca_file(FILE_JADWAL):
        if len(p) == 7:
            data.append({"id": int(p[0]), "matkul": p[1], "hari": p[2],
                         "mulai": p[3], "selesai": p[4],
                         "ruangan": p[5], "dosen": p[6]})
    return data


def simpan_jadwal(jadwal):
    baris = [[str(j["id"]), j["matkul"], j["hari"], j["mulai"],
              j["selesai"], j["ruangan"], j["dosen"]] for j in jadwal]
    tulis_file(FILE_JADWAL, baris)


def muat_tugas():
    data = []
    for p in baca_file(FILE_TUGAS):
        if len(p) == 5:
            data.append({"id": int(p[0]), "matkul": p[1], "judul": p[2],
                         "deadline": p[3], "status": p[4]})
    return data


def simpan_tugas(tugas):
    baris = [[str(t["id"]), t["matkul"], t["judul"],
              t["deadline"], t["status"]] for t in tugas]
    tulis_file(FILE_TUGAS, baris)


def id_baru(data):
    terbesar = 0
    for item in data:
        if item["id"] > terbesar:
            terbesar = item["id"]
    return terbesar + 1


# ====================================================================
# BAGIAN 3: SEARCHING & SORTING (manual)
# ====================================================================

def urutkan(data, fungsi_kunci):
    """Insertion sort manual. fungsi_kunci menentukan nilai pembanding."""
    hasil = data[:]
    for i in range(1, len(hasil)):
        sekarang = hasil[i]
        j = i - 1
        while j >= 0 and fungsi_kunci(hasil[j]) > fungsi_kunci(sekarang):
            hasil[j + 1] = hasil[j]
            j -= 1
        hasil[j + 1] = sekarang
    return hasil


def kunci_jadwal(j):
    # urut berdasarkan hari lalu jam mulai
    return (HARI.index(j["hari"]), jam_ke_menit(j["mulai"]))


def kunci_tugas(t):
    return t["deadline"]  # format YYYY-MM-DD bisa dibandingkan sebagai string


def cari_by_id(data, target_id):
    """Linear search berdasarkan id."""
    for item in data:
        if item["id"] == target_id:
            return item
    return None


def cari_kata(data, kata, daftar_field):
    """Linear search: kata kunci ada di salah satu field (tidak peka huruf besar/kecil)."""
    kata = kata.lower()
    hasil = []
    for item in data:
        for field in daftar_field:
            if kata in item[field].lower():
                hasil.append(item)
                break
    return hasil


# ====================================================================
# BAGIAN 4: LOGIKA BENTROK
# ====================================================================

def cek_bentrok(jadwal, hari, mulai, selesai, abaikan_id=None):
    """Kembalikan list jadwal yang bentrok (hari sama & jam tumpang tindih)."""
    bentrok = []
    mulai_baru = jam_ke_menit(mulai)
    selesai_baru = jam_ke_menit(selesai)
    for j in jadwal:
        if j["id"] == abaikan_id or j["hari"] != hari:
            continue
        mulai_lama = jam_ke_menit(j["mulai"])
        selesai_lama = jam_ke_menit(j["selesai"])
        if mulai_baru < selesai_lama and mulai_lama < selesai_baru:
            bentrok.append(j)
    return bentrok


def input_rentang_jam():
    while True:
        mulai = input_jam("  Jam mulai (HH:MM)   : ")
        selesai = input_jam("  Jam selesai (HH:MM) : ")
        if jam_ke_menit(mulai) < jam_ke_menit(selesai):
            return mulai, selesai
        print("  [!] Jam selesai harus lebih besar dari jam mulai.")


# ====================================================================
# BAGIAN 5: TAMPILAN
# ====================================================================

def garis(panjang=78):
    print("-" * panjang)


def tampil_jadwal(daftar):
    if not daftar:
        print("  (Belum ada data jadwal)")
        return
    garis()
    print(f"{'ID':<4}{'Mata Kuliah':<24}{'Hari':<9}{'Jam':<13}{'Ruang':<9}{'Dosen'}")
    garis()
    for j in daftar:
        jam = f"{j['mulai']}-{j['selesai']}"
        print(f"{j['id']:<4}{j['matkul'][:22]:<24}{j['hari']:<9}"
              f"{jam:<13}{j['ruangan'][:7]:<9}{j['dosen']}")
    garis()


def label_deadline(t):
    """Tandai tugas yang sudah lewat deadline / hampir deadline."""
    if t["status"] == "Selesai":
        return "OK"
    sisa = (datetime.strptime(t["deadline"], "%Y-%m-%d").date() - date.today()).days
    if sisa < 0:
        return f"TERLAMBAT {-sisa} hari"
    if sisa == 0:
        return "HARI INI!"
    if sisa <= 3:
        return f"{sisa} hari lagi (segera)"
    return f"{sisa} hari lagi"


def tampil_tugas(daftar):
    if not daftar:
        print("  (Belum ada data tugas)")
        return
    garis()
    print(f"{'ID':<4}{'Mata Kuliah':<20}{'Tugas':<24}{'Deadline':<12}{'Status':<9}{'Keterangan'}")
    garis()
    for t in daftar:
        print(f"{t['id']:<4}{t['matkul'][:18]:<20}{t['judul'][:22]:<24}"
              f"{t['deadline']:<12}{t['status']:<9}{label_deadline(t)}")
    garis()


# ====================================================================
# BAGIAN 6: CRUD JADWAL
# ====================================================================

def tambah_jadwal(jadwal):
    print("\n=== TAMBAH JADWAL ===")
    matkul = input_teks("  Nama mata kuliah : ").title()
    hari = input_hari()
    mulai, selesai = input_rentang_jam()
    bentrok = cek_bentrok(jadwal, hari, mulai, selesai)
    if bentrok:
        print("\n  [!] BENTROK dengan jadwal berikut, data tidak disimpan:")
        tampil_jadwal(bentrok)
        return
    ruangan = input_teks("  Ruangan          : ").upper()
    dosen = input_teks("  Dosen            : ").title()
    jadwal.append({"id": id_baru(jadwal), "matkul": matkul, "hari": hari,
                   "mulai": mulai, "selesai": selesai,
                   "ruangan": ruangan, "dosen": dosen})
    simpan_jadwal(jadwal)
    print("  [OK] Jadwal berhasil ditambahkan.")


def lihat_jadwal(jadwal):
    print("\n=== JADWAL MINGGUAN (urut hari & jam) ===")
    tampil_jadwal(urutkan(jadwal, kunci_jadwal))


def ubah_jadwal(jadwal):
    print("\n=== UBAH JADWAL ===")
    tampil_jadwal(urutkan(jadwal, kunci_jadwal))
    if not jadwal:
        return
    target = cari_by_id(jadwal, input_angka("  ID jadwal yang diubah: ", 1, 10**6))
    if target is None:
        print("  [!] ID tidak ditemukan.")
        return
    print("  (Kosongkan lalu Enter untuk mempertahankan nilai lama)")
    matkul = input_teks(f"  Mata kuliah [{target['matkul']}]: ", True)
    ruangan = input_teks(f"  Ruangan [{target['ruangan']}]: ", True)
    dosen = input_teks(f"  Dosen [{target['dosen']}]: ", True)
    ubah_waktu = input("  Ubah hari/jam? (y/n): ").strip().lower() == "y"

    hari, mulai, selesai = target["hari"], target["mulai"], target["selesai"]
    if ubah_waktu:
        hari = input_hari()
        mulai, selesai = input_rentang_jam()
        bentrok = cek_bentrok(jadwal, hari, mulai, selesai, target["id"])
        if bentrok:
            print("\n  [!] BENTROK, perubahan dibatalkan:")
            tampil_jadwal(bentrok)
            return

    if matkul:
        target["matkul"] = matkul.title()
    if ruangan:
        target["ruangan"] = ruangan.upper()
    if dosen:
        target["dosen"] = dosen.title()
    target["hari"], target["mulai"], target["selesai"] = hari, mulai, selesai
    simpan_jadwal(jadwal)
    print("  [OK] Jadwal berhasil diubah.")


def hapus_jadwal(jadwal):
    print("\n=== HAPUS JADWAL ===")
    tampil_jadwal(urutkan(jadwal, kunci_jadwal))
    if not jadwal:
        return
    target = cari_by_id(jadwal, input_angka("  ID jadwal yang dihapus: ", 1, 10**6))
    if target is None:
        print("  [!] ID tidak ditemukan.")
        return
    if input(f"  Yakin hapus '{target['matkul']}'? (y/n): ").strip().lower() == "y":
        jadwal.remove(target)
        simpan_jadwal(jadwal)
        print("  [OK] Jadwal dihapus.")
    else:
        print("  Dibatalkan.")


def cari_jadwal(jadwal):
    print("\n=== CARI JADWAL ===")
    kata = input_teks("  Kata kunci (matkul/hari/dosen/ruangan): ")
    hasil = cari_kata(jadwal, kata, ("matkul", "hari", "dosen", "ruangan"))
    tampil_jadwal(urutkan(hasil, kunci_jadwal))


# ====================================================================
# BAGIAN 7: CRUD TUGAS
# ====================================================================

def daftar_matkul(jadwal):
    """Set: kumpulan nama matkul unik dari jadwal."""
    return {j["matkul"] for j in jadwal}


def tambah_tugas(tugas, jadwal):
    print("\n=== TAMBAH TUGAS ===")
    unik = sorted(daftar_matkul(jadwal))
    if unik:
        print("  Matkul terdaftar: " + ", ".join(unik))
    matkul = input_teks("  Mata kuliah : ").title()
    if unik and matkul not in daftar_matkul(jadwal):
        print("  [!] Catatan: matkul belum ada di jadwal (tetap disimpan).")
    judul = input_teks("  Judul tugas : ")
    deadline = input_tanggal("  Deadline (YYYY-MM-DD): ")
    tugas.append({"id": id_baru(tugas), "matkul": matkul, "judul": judul,
                  "deadline": deadline, "status": STATUS[0]})
    simpan_tugas(tugas)
    print("  [OK] Tugas berhasil ditambahkan.")


def lihat_tugas(tugas):
    print("\n=== DAFTAR TUGAS (urut deadline terdekat) ===")
    tampil_tugas(urutkan(tugas, kunci_tugas))


def ubah_tugas(tugas):
    print("\n=== UBAH TUGAS ===")
    tampil_tugas(urutkan(tugas, kunci_tugas))
    if not tugas:
        return
    target = cari_by_id(tugas, input_angka("  ID tugas yang diubah: ", 1, 10**6))
    if target is None:
        print("  [!] ID tidak ditemukan.")
        return
    print("  (Kosongkan lalu Enter untuk mempertahankan nilai lama)")
    matkul = input_teks(f"  Mata kuliah [{target['matkul']}]: ", True)
    judul = input_teks(f"  Judul [{target['judul']}]: ", True)
    deadline = input(f"  Deadline [{target['deadline']}]: ").strip()
    while deadline and not valid_tanggal(deadline):
        print("  [!] Format tanggal salah. Contoh: 2026-12-31")
        deadline = input(f"  Deadline [{target['deadline']}]: ").strip()
    status = input(f"  Status 1=Belum, 2=Selesai [{target['status']}]: ").strip()

    if matkul:
        target["matkul"] = matkul.title()
    if judul:
        target["judul"] = judul
    if deadline:
        target["deadline"] = deadline
    if status in ("1", "2"):
        target["status"] = STATUS[int(status) - 1]
    simpan_tugas(tugas)
    print("  [OK] Tugas berhasil diubah.")


def hapus_tugas(tugas):
    print("\n=== HAPUS TUGAS ===")
    tampil_tugas(urutkan(tugas, kunci_tugas))
    if not tugas:
        return
    target = cari_by_id(tugas, input_angka("  ID tugas yang dihapus: ", 1, 10**6))
    if target is None:
        print("  [!] ID tidak ditemukan.")
        return
    if input(f"  Yakin hapus '{target['judul']}'? (y/n): ").strip().lower() == "y":
        tugas.remove(target)
        simpan_tugas(tugas)
        print("  [OK] Tugas dihapus.")
    else:
        print("  Dibatalkan.")


def cari_tugas(tugas):
    print("\n=== CARI TUGAS ===")
    kata = input_teks("  Kata kunci (matkul/judul/status): ")
    hasil = cari_kata(tugas, kata, ("matkul", "judul", "status"))
    tampil_tugas(urutkan(hasil, kunci_tugas))


def tugas_mendesak(tugas):
    print("\n=== TUGAS BELUM SELESAI (deadline terdekat) ===")
    belum = [t for t in tugas if t["status"] == "Belum"]
    tampil_tugas(urutkan(belum, kunci_tugas))


# ====================================================================
# BAGIAN 8: MENU
# ====================================================================

def menu_jadwal(jadwal):
    pilihan_menu = {
        "1": ("Tambah jadwal", lambda: tambah_jadwal(jadwal)),
        "2": ("Lihat jadwal", lambda: lihat_jadwal(jadwal)),
        "3": ("Ubah jadwal", lambda: ubah_jadwal(jadwal)),
        "4": ("Hapus jadwal", lambda: hapus_jadwal(jadwal)),
        "5": ("Cari jadwal", lambda: cari_jadwal(jadwal)),
    }
    while True:
        print("\n--- MENU JADWAL KULIAH ---")
        for kode, (nama, _) in pilihan_menu.items():
            print(f"  {kode}. {nama}")
        print("  0. Kembali")
        pilih = input("Pilih: ").strip()
        if pilih == "0":
            return
        if pilih in pilihan_menu:
            pilihan_menu[pilih][1]()
            tunggu()
        else:
            print("  [!] Pilihan tidak valid.")


def menu_tugas(tugas, jadwal):
    pilihan_menu = {
        "1": ("Tambah tugas", lambda: tambah_tugas(tugas, jadwal)),
        "2": ("Lihat semua tugas", lambda: lihat_tugas(tugas)),
        "3": ("Ubah tugas / tandai selesai", lambda: ubah_tugas(tugas)),
        "4": ("Hapus tugas", lambda: hapus_tugas(tugas)),
        "5": ("Cari tugas", lambda: cari_tugas(tugas)),
        "6": ("Tugas mendesak (belum selesai)", lambda: tugas_mendesak(tugas)),
    }
    while True:
        print("\n--- MENU TUGAS ---")
        for kode, (nama, _) in pilihan_menu.items():
            print(f"  {kode}. {nama}")
        print("  0. Kembali")
        pilih = input("Pilih: ").strip()
        if pilih == "0":
            return
        if pilih in pilihan_menu:
            pilihan_menu[pilih][1]()
            tunggu()
        else:
            print("  [!] Pilihan tidak valid.")


def main():
    jadwal = muat_jadwal()
    tugas = muat_tugas()
    while True:
        print("\n" + "=" * 40)
        print("   CAMPUSFLOW PLANNER ACADEMIC")
        print("=" * 40)
        print("  1. Kelola Jadwal Kuliah")
        print("  2. Kelola Tugas")
        print("  0. Keluar")
        pilih = input("Pilih: ").strip()
        if pilih == "1":
            menu_jadwal(jadwal)
        elif pilih == "2":
            menu_tugas(tugas, jadwal)
        elif pilih == "0":
            print("Terima kasih, semangat kuliahnya!")
            break
        else:
            print("  [!] Pilihan tidak valid.")


if __name__ == "__main__":
    main()