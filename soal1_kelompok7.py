# Sistem Pengolahan Nilai Mahasiswa


def show_menu():
    print("\n=== Sistem Pengolahan Nilai Mahasiswa ===")
    print("1. Lihat daftar nilai")
    print("2. Tambah mahasiswa")
    print("3. Ubah nilai mahasiswa")
    print("4. Cari mahasiswa")
    print("5. Statistik kelas")
    print("6. Peringkat 3 besar")
    print("0. Keluar")


def read_int(prompt, minimum, maximum):
    while True:
        try:
            number = int(input(prompt))
        except ValueError:
            print("Masukkan bilangan bulat.")
            continue

        if minimum <= number <= maximum:
            return number
        print(f"Masukkan angka dari {minimum} sampai {maximum}.")


def calculate_score(student):
    # Urutan data: NPM, nama, tugas, UTS, UAS, lalu kehadiran
    assignment_score = student[2]
    midterm_score = student[3]
    exam_score = student[4]

    final_score = assignment_score * 0.20 + midterm_score * 0.30 + exam_score * 0.50
    return round(final_score, 2)


def get_grade(score, attendance, grade_names, grade_limits):
    # Kehadiran mengubah huruf, tapi nilai angka tetap ditampilkan
    if attendance < 11:
        return "E (kehadiran)"

    # Cek dari batas tertinggi: kalau nilai 82, batas 85 dilewati, lalu batas 80 cocok
    for index in range(len(grade_limits)):
        if score >= grade_limits[index]:
            return grade_names[index]
    return "E"


def is_passing(grade):
    return grade not in ("D", "E", "E (kehadiran)")


def find_student(students, npm):
    for student in students:
        if student[0] == npm:
            return student
    return None


def show_students(students, grade_names, grade_limits):
    if not students:
        print("Data mahasiswa kosong.")
        return

    name_width = 12
    for student in students:
        name_width = max(name_width, len(student[1]))
    print(f"{'NPM':<9} {'Nama':<{name_width}} {'Tugas':>5} {'UTS':>3} "
          f"{'UAS':>3} {'Hadir':>5} {'NA':>7}  {'Huruf':<14} Keterangan")
    for student in students:
        npm, name, assignment, midterm, final_exam, attendance = student
        score = calculate_score(student)
        grade = get_grade(score, attendance, grade_names, grade_limits)
        if is_passing(grade):
            status = "LULUS"
        else:
            status = "TIDAK LULUS"
        print(f"{npm:<9} {name:<{name_width}} {assignment:>5} {midterm:>3} "
              f"{final_exam:>3} {attendance:>5} {score:>7.2f}  {grade:<14} {status}")


def add_student(students):
    while True:
        npm = input("NPM: ").strip()
        if len(npm) != 7 or not (npm.isascii() and npm.isdigit()):
            print("NPM harus 7 digit angka.")
        elif find_student(students, npm) is not None:
            print("NPM sudah terdaftar.")
        else:
            break

    name = input("Nama: ").strip()
    while not name:
        print("Nama tidak boleh kosong.")
        name = input("Nama: ").strip()

    assignment = read_int("Nilai tugas: ", 0, 100)
    midterm = read_int("Nilai UTS: ", 0, 100)
    final_exam = read_int("Nilai UAS: ", 0, 100)
    attendance = read_int("Jumlah hadir: ", 0, 14)
    students.append([npm, name, assignment, midterm, final_exam, attendance])
    print("Mahasiswa berhasil ditambahkan.")


def edit_student(students):
    npm = input("NPM yang ingin diubah: ").strip()
    student = find_student(students, npm)
    if student is None:
        print("Mahasiswa tidak ditemukan.")
        return

    print("1. Tugas | 2. UTS | 3. UAS | 4. Hadir")
    component = read_int("Komponen: ", 1, 4)
    if component == 4:
        maximum = 14
    else:
        maximum = 100
    # Tugas ada di indeks 2, UTS di 3, UAS di 4, dan kehadiran di 5.
    index = component + 1
    new_score = read_int("Nilai baru: ", 0, maximum)
    student[index] = new_score
    print("Data berhasil diubah.")


def search_students(students, grade_names, grade_limits):
    keyword = input("Cari NPM atau nama: ").strip().lower()
    if not keyword:
        print("Kata kunci tidak boleh kosong.")
        return

    matches = []
    for student in students:
        if keyword == student[0] or keyword in student[1].lower():
            matches.append(student)

    if matches:
        show_students(matches, grade_names, grade_limits)
    else:
        print("Mahasiswa tidak ditemukan.")


def show_statistics(students, grade_names, grade_limits):
    if not students:
        print("Belum ada data untuk statistik.")
        return

    grade_count = [0] * len(grade_names)
    total_score = 0
    passing_count = 0
    highest = students[0]
    lowest = students[0]

    for student in students:
        score = calculate_score(student)
        grade = get_grade(score, student[5], grade_names, grade_limits)
        # Dalam statistik, E karena kehadiran masuk ke hitungan E.
        if grade == "E (kehadiran)":
            grade = "E"
        grade_index = grade_names.index(grade)
        grade_count[grade_index] += 1
        total_score += score

        if is_passing(grade):
            passing_count += 1
        if score > calculate_score(highest):
            highest = student
        if score < calculate_score(lowest):
            lowest = student

    print(f"Jumlah mahasiswa : {len(students)}")
    print(f"Rata-rata kelas  : {total_score / len(students):.2f}")
    print(f"Tertinggi        : {highest[1]} ({calculate_score(highest):.2f})")
    print(f"Terendah         : {lowest[1]} ({calculate_score(lowest):.2f})")
    print(f"Lulus            : {passing_count}")
    print(f"Tidak lulus      : {len(students) - passing_count}")
    distribution = []
    for index in range(len(grade_count)):
        if grade_count[index] > 0:
            distribution.append(f"{grade_names[index]}={grade_count[index]}")
    print("Distribusi       : " + " ".join(distribution))


def show_top_three(students):
    selected = []
    print("PERINGKAT 3 BESAR")
    for rank in range(1, 4):
        best = None
        for student in students:
            if student[5] < 11 or student[0] in selected:
                continue
            if best is None or calculate_score(student) > calculate_score(best):
                best = student

        if best is None:
            if rank == 1:
                print("Belum ada mahasiswa yang memenuhi syarat peringkat.")
            break

        selected.append(best[0])
        print(f"{rank}. {best[1]} {calculate_score(best):.2f}")


def main():
    # NPM disimpan sebagai teks supaya angka nol di depan tetap ada.
    students = [
        ["2531001", "Andi", 80, 75, 88, 14],
        ["2531002", "Siti", 90, 85, 92, 13],
        ["2531003", "Budi", 70, 60, 55, 12],
        ["2531004", "Rina", 85, 78, 80, 9],
        ["2531005", "Dewi", 60, 50, 40, 14],
        ["2531006", "Yoga", 75, 82, 70, 11],
    ]
    grade_names = ["A", "A-", "B+", "B", "B-", "C+", "C", "D", "E"]
    grade_limits = [85, 80, 75, 70, 65, 60, 55, 45, 0]

    while True:
        show_menu()
        choice = read_int("Pilih menu: ", 0, 6)
        if choice == 0:
            print("Program selesai.")
            break
        elif choice == 1:
            show_students(students, grade_names, grade_limits)
        elif choice == 2:
            add_student(students)
        elif choice == 3:
            edit_student(students)
        elif choice == 4:
            search_students(students, grade_names, grade_limits)
        elif choice == 5:
            show_statistics(students, grade_names, grade_limits)
        else:
            show_top_three(students)


main()
