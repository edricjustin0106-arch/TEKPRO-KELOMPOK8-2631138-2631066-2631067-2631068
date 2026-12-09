# Sistem Parkir Gedung


def create_slots(motor_slots, car_slots):
    slots = []
    for number in range(1, motor_slots + 1):
        slots.append([f"M{number:02d}", "motor", ""])
    for number in range(1, car_slots + 1):
        slots.append([f"C{number:02d}", "mobil", ""])
    return slots


def show_menu():
    print("\n=== Sistem Parkir Gedung ===")
    print("1. Kendaraan masuk")
    print("2. Kendaraan keluar")
    print("3. Denah slot")
    print("4. Cari kendaraan")
    print("5. Rekap")
    print("0. Tutup")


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


def parse_time(clock):
    parts = clock.split(":")
    if len(parts) != 2:
        return None

    hour, minute = parts
    if len(hour) != 2 or len(minute) != 2:
        return None
    if not (hour.isascii() and hour.isdigit() and minute.isascii() and minute.isdigit()):
        return None

    hour = int(hour)
    minute = int(minute)
    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return hour * 60 + minute
    return None


def format_time(minutes):
    hours = minutes // 60
    remaining_minutes = minutes % 60
    return f"{hours:02d}:{remaining_minutes:02d}"


def format_duration(minutes):
    hours = minutes // 60
    remaining_minutes = minutes % 60
    return f"{hours} jam {remaining_minutes} menit"


def rupiah(amount):
    return f"Rp{amount:,}".replace(",", ".")


def read_plate():
    while True:
        plate = " ".join(input("Plat: ").upper().split())
        if plate:
            return plate
        print("Plat tidak boleh kosong.")


def find_vehicle(parked, plate):
    for vehicle in parked:
        if vehicle[1] == plate:
            return vehicle
    return None


def find_empty_slot(slots, vehicle_type):
    for slot in slots:
        slot_code, slot_type, occupied_plate = slot
        if slot_type == vehicle_type and occupied_plate == "":
            return slot
    return None


def vehicle_entry(slots, parked, history):
    plate = read_plate()
    if find_vehicle(parked, plate) is not None:
        print("Plat tersebut masih di dalam.")
        return

    type_choice = read_int("Jenis kendaraan (1 motor, 2 mobil): ", 1, 2)
    if type_choice == 1:
        vehicle_type = "motor"
    else:
        vehicle_type = "mobil"
    entry_minutes = parse_time(input("Jam masuk (HH:MM): ").strip())
    if entry_minutes is None:
        print("Format jam salah. Contoh yang benar: 08:05.")
        return

    slot = find_empty_slot(slots, vehicle_type)
    if slot is None:
        print("PARKIR PENUH")
        return

    # Tiket berikutnya memakai total kendaraan yang pernah masuk ditambah satu.
    next_number = len(parked) + len(history) + 1
    ticket_no = f"T{next_number:03d}"
    slot[2] = plate
    parked.append([ticket_no, plate, vehicle_type, slot[0], entry_minutes])
    print(f"Karcis {ticket_no} | {plate} | Slot {slot[0]} | {format_time(entry_minutes)}")


def calculate_fee(duration, vehicle_type, is_member, lost_ticket):
    # Contoh: 61 menit = 1 jam penuh dan sisa 1 menit.
    billed_hours = duration // 60
    remaining_minutes = duration % 60
    if remaining_minutes > 0:
        billed_hours = billed_hours + 1

    # Tarif per jam dihitung setelah memeriksa aturan parkir gratis.
    if duration <= 15 or is_member:
        base_fee = 0
        parking_fee = 0
    elif vehicle_type == "motor":
        base_fee = 2000 + 1000 * (billed_hours - 1)
        parking_fee = min(base_fee, 10000)
    else:
        base_fee = 5000 + 3000 * (billed_hours - 1)
        parking_fee = min(base_fee, 25000)

    fine = 0
    if lost_ticket:
        fine = 25000
    return billed_hours, base_fee, parking_fee, fine


def vehicle_exit(slots, members, parked, history):
    plate = read_plate()
    vehicle = find_vehicle(parked, plate)
    if vehicle is None:
        print("Kendaraan tidak ditemukan.")
        return

    ticket_no, plate, vehicle_type, slot_code, entry_minutes = vehicle
    exit_minutes = parse_time(input("Jam keluar (HH:MM): ").strip())
    if exit_minutes is None:
        print("Format jam salah. Contoh yang benar: 08:05.")
        return
    if exit_minutes < entry_minutes:
        print("Jam keluar tidak boleh lebih awal dari jam masuk.")
        return

    while True:
        answer = input("Karcis hilang? (y/n): ").strip().lower()
        if answer in ("y", "n"):
            break
        print("Ketik y atau n.")

    duration = exit_minutes - entry_minutes
    is_member = plate in members
    lost_ticket = answer == "y"
    billed_hours, base_fee, parking_fee, fine = calculate_fee(
        duration, vehicle_type, is_member, lost_ticket
    )
    total = parking_fee + fine
    history.append([ticket_no, plate, vehicle_type, duration, total])
    parked.remove(vehicle)
    for slot in slots:
        if slot[0] == slot_code:
            slot[2] = ""
            break

    print(f"Struk {ticket_no} | {plate} | Durasi {format_duration(duration)}")
    if parking_fee == 0:
        if is_member:
            reason = "member"
        else:
            reason = "durasi <= 15 menit"
        print(f"Tarif parkir: {rupiah(parking_fee)} (gratis, {reason})")
    elif base_fee > parking_fee:
        print(f"Tarif parkir ({billed_hours} jam): {rupiah(base_fee)} "
              f"-> maksimum {rupiah(parking_fee)}")
    else:
        print(f"Tarif parkir ({billed_hours} jam): {rupiah(parking_fee)}")
    if fine:
        print(f"Denda karcis hilang: {rupiah(fine)}")
    print(f"TOTAL: {rupiah(total)}")


def show_slots(slots):
    empty_motor = 0
    empty_car = 0
    labels = []
    column_width = 0
    for slot_code, vehicle_type, plate in slots:
        if plate == "":
            display_plate = "----"
            if vehicle_type == "motor":
                empty_motor += 1
            else:
                empty_car += 1
        else:
            display_plate = plate

        label = f"[{slot_code}: {display_plate}]"
        labels.append(label)
        column_width = max(column_width, len(label))

    print("\n=== Denah Slot Parkir ===")
    row = []
    for label in labels:
        # Tambah spasi di kanan agar awal setiap kolom selalu sejajar.
        row.append(label.ljust(column_width))
        if len(row) == 3:
            print("  ".join(row).rstrip())
            row = []

    if row:
        print("  ".join(row).rstrip())
    print()
    print(f"Slot kosong: motor {empty_motor}, mobil {empty_car}")


def search_vehicle(parked):
    vehicle = find_vehicle(parked, read_plate())
    if vehicle is None:
        print("Kendaraan tidak ditemukan.")
        return

    print(f"{vehicle[1]} | Slot {vehicle[3]} | Jam masuk {format_time(vehicle[4])}")


def show_summary(parked, history):
    print(f"Masuk {len(parked) + len(history)} | Keluar {len(history)} | Di dalam {len(parked)}")
    motor_income = 0
    car_income = 0
    free_count = 0
    longest = None

    for record in history:
        ticket_no, plate, vehicle_type, duration, fee = record
        if vehicle_type == "motor":
            motor_income += fee
        else:
            car_income += fee
        if fee == 0:
            free_count += 1
        if longest is None or duration > longest[3]:
            longest = record

    print(f"Pendapatan motor : {rupiah(motor_income)}")
    print(f"Pendapatan mobil : {rupiah(car_income)}")
    print(f"Total            : {rupiah(motor_income + car_income)}")
    print(f"Parkir gratis    : {free_count} kendaraan")
    if longest is None:
        print("Belum ada kendaraan yang keluar.")
    else:
        print(f"Durasi terlama   : {longest[1]} ({format_duration(longest[3])})")


def main():
    slots = create_slots(6, 4)
    members = ["BP 1234 AA", "BP 5678 BB"]
    parked = []
    history = []

    while True:
        show_menu()
        choice = read_int("Pilih menu: ", 0, 5)
        if choice == 0:
            print("Program selesai.")
            break
        elif choice == 1:
            vehicle_entry(slots, parked, history)
        elif choice == 2:
            vehicle_exit(slots, members, parked, history)
        elif choice == 3:
            show_slots(slots)
        elif choice == 4:
            search_vehicle(parked)
        else:
            show_summary(parked, history)


main()
