accounts = [
    [1001, "Andi", "123456", 2500000, "Silver", False, 0],
    [1002, "Siti", "654321", 15000000, "Gold", False, 0],
    [1003, "Budi", "111222", 300000, "Silver", False, 0]
]

transactions = []

login_attempts = []

admin_pin = "999999"
next_trx_no = 1

def get_number(message):
    """Meminta input angka dan mengulang jika input tidak valid."""
    while True:
        try:
            return int(input(message))
        except ValueError:
            print("Input harus berupa angka. Silakan coba lagi.")


def format_rupiah(amount):
    """Mengubah angka menjadi format Rupiah."""
    return "Rp{:,.0f}".format(amount).replace(",", ".")


def find_account(acc_no):
    """Mencari rekening berdasarkan nomor rekening."""
    for account in accounts:
        if account[0] == acc_no:
            return account
    return None


def get_login_attempt(acc_no):
    """Mengambil data percobaan login atau membuat data baru."""
    for attempt in login_attempts:
        if attempt[0] == acc_no:
            return attempt
    new_attempt = [acc_no, 0]
    login_attempts.append(new_attempt)
    return new_attempt


def validate_pin(pin):
    """Memastikan PIN terdiri dari tepat 6 digit angka."""
    return pin.isdigit() and len(pin) == 6


def add_transaction(acc_no, trx_type, amount, balance_after):
    """Mencatat transaksi ke dalam list transactions."""
    global next_trx_no
    transactions.append([
        next_trx_no, acc_no, trx_type, amount, balance_after
    ])
    next_trx_no += 1


def show_main_menu():
    print("\n========== BANK MINI ==========")
    print("1. Login nasabah")
    print("2. Buka rekening baru")
    print("3. Menu admin")
    print("0. Keluar")
    print("===============================")

def login():
    print("\n========== LOGIN NASABAH ==========")
    acc_no = get_number("Nomor rekening: ")
    account = find_account(acc_no)

    if account is None:
        print("Nomor rekening tidak ditemukan.")
        return None

    if account[5]:
        print("Rekening sedang diblokir. Silakan hubungi admin.")
        return None

    attempt = get_login_attempt(acc_no)

    while attempt[1] < 3:
        pin = input("Masukkan PIN: ")

        if pin == account[2]:
            attempt[1] = 0
            print("Login berhasil. Selamat datang,", account[1])
            return account

        attempt[1] += 1
        remaining = 3 - attempt[1]
        print("PIN salah.")

        if attempt[1] == 3:
            account[5] = True
            print("Rekening diblokir karena 3 kali salah PIN.")
            return None
        else:
            print("Sisa kesempatan:", remaining)

    return None


def open_account():
    print("\n========== BUKA REKENING ==========")

    while True:
        name = input("Nama nasabah: ").strip()
        if name:
            break
        print("Nama tidak boleh kosong.")

    while True:
        pin = input("Buat PIN (6 digit): ")
        if validate_pin(pin):
            confirm_pin = input("Ulangi PIN: ")
            if pin == confirm_pin:
                break
            print("PIN tidak sama. Silakan ulangi.")
        else:
            print("PIN harus tepat 6 digit angka.")

    while True:
        initial_deposit = get_number("Setoran awal (minimal Rp100.000): ")
        if initial_deposit >= 100000:
            break
        print("Setoran awal minimal Rp100.000.")

    account_type = "Gold" if initial_deposit >= 10000000 else "Silver"
    new_acc_no = max([account[0] for account in accounts], default=1000) + 1

    new_account = [
        new_acc_no, name, pin, initial_deposit, account_type, False, 0
    ]
    accounts.append(new_account)
    add_transaction(new_acc_no, "SETOR", initial_deposit, initial_deposit)

    print("\nRekening berhasil dibuat!")
    print("Nomor rekening :", new_acc_no)
    print("Nama            :", name)
    print("Jenis rekening  :", account_type)
    print("Saldo awal      :", format_rupiah(initial_deposit))

def customer_menu(account):
    while True:
        print("\n========== MENU NASABAH ==========")
        print("1. Cek saldo")
        print("2. Tarik tunai")
        print("3. Setor tunai")
        print("4. Transfer")
        print("5. Mutasi rekening")
        print("6. Ganti PIN")
        print("0. Logout")

        choice = get_number("Pilih menu: ")

        if choice == 1:
            check_balance(account)
        elif choice == 2:
            withdraw(account)
        elif choice == 3:
            deposit(account)
        elif choice == 4:
            transfer(account)
        elif choice == 5:
            show_mutations(account)
        elif choice == 6:
            change_pin(account)
        elif choice == 0:
            print("Logout berhasil.")
            break
        else:
            print("Pilihan tidak tersedia.")


def check_balance(account):
    print("\nNama  :", account[1])
    print("Saldo :", format_rupiah(account[3]))


def withdraw(account):
    print("\n========== TARIK TUNAI ==========")
    amount = get_number("Jumlah penarikan: ")

    # Urutan pengecekan mengikuti ketentuan soal.
    if amount < 50000 or amount % 50000 != 0:
        print("Penarikan ditolak: nominal harus minimal Rp50.000 dan kelipatan Rp50.000.")
        return

    if account[3] - amount < 50000:
        print("Penarikan ditolak: saldo tersisa minimal Rp50.000.")
        return

    daily_limit = 5000000 if account[4] == "Silver" else 10000000
    if account[6] + amount > daily_limit:
        print("Penarikan ditolak: batas penarikan harian terlampaui.")
        return

    account[3] -= amount
    account[6] += amount
    add_transaction(account[0], "TARIK", amount, account[3])

    print("Tarik tunai berhasil.")
    print("Saldo sekarang:", format_rupiah(account[3]))


def deposit(account):
    print("\n========== SETOR TUNAI ==========")
    amount = get_number("Jumlah setoran: ")

    if amount < 10000:
        print("Setoran ditolak: minimal Rp10.000.")
        return

    account[3] += amount
    add_transaction(account[0], "SETOR", amount, account[3])

    print("Setor tunai berhasil.")
    print("Saldo sekarang:", format_rupiah(account[3]))


def transfer(account):
    print("\n========== TRANSFER ==========")
    target_no = get_number("Nomor rekening tujuan: ")
    target = find_account(target_no)

    if target is None:
        print("Rekening tujuan tidak ditemukan.")
        return

    if target[0] == account[0]:
        print("Transfer ditolak: tidak boleh transfer ke rekening sendiri.")
        return

    if target[5]:
        print("Transfer ditolak: rekening tujuan sedang diblokir.")
        return

    amount = get_number("Jumlah transfer: ")
    if amount <= 0:
        print("Jumlah transfer harus lebih dari Rp0.")
        return

    admin_fee = 2500 if account[4] == "Silver" else 0
    total_deduction = amount + admin_fee

    if account[3] - total_deduction < 50000:
        print("Transfer ditolak: saldo tersisa setelah transfer dan biaya harus minimal Rp50.000.")
        return

    account[3] -= total_deduction
    target[3] += amount

    add_transaction(account[0], "TRANSFER KELUAR", amount, account[3])
    add_transaction(target[0], "TRANSFER MASUK", amount, target[3])

    print("Transfer berhasil.")
    print("Penerima       :", target[1])
    print("Jumlah transfer:", format_rupiah(amount))
    print("Biaya admin    :", format_rupiah(admin_fee))
    print("Saldo sekarang :", format_rupiah(account[3]))


def show_mutations(account):
    print("\n========== MUTASI REKENING ==========")
    print("MUTASI", account[0])

    account_transactions = [
        trx for trx in transactions if trx[1] == account[0]
    ]

    if not account_transactions:
        print("Belum ada transaksi.")
        return

    latest_transactions = account_transactions[-5:][::-1]

    for trx in latest_transactions:
        print(
            "{} {} {} | Saldo {}".format(
                trx[2],
                format_rupiah(trx[3]),
                "",
                format_rupiah(trx[4])
            )
        )


def change_pin(account):
    print("\n========== GANTI PIN ==========")
    old_pin = input("Masukkan PIN lama: ")

    if old_pin != account[2]:
        print("PIN lama salah.")
        return

    while True:
        new_pin = input("Masukkan PIN baru (6 digit): ")
        if not validate_pin(new_pin):
            print("PIN harus tepat 6 digit angka.")
            continue

        confirm_pin = input("Ulangi PIN baru: ")
        if new_pin != confirm_pin:
            print("PIN baru tidak sama.")
            continue

        if new_pin == old_pin:
            print("PIN baru harus berbeda dari PIN lama.")
            continue

        account[2] = new_pin
        print("PIN berhasil diubah.")
        break

def admin_menu():
    print("\n========== LOGIN ADMIN ==========")
    pin = input("Masukkan PIN admin: ")

    if pin != admin_pin:
        print("PIN admin salah.")
        return

    while True:
        print("\n========== MENU ADMIN ==========")
        print("1. Proses akhir bulan")
        print("2. Buka blokir rekening")
        print("3. Rekap bank")
        print("0. Kembali")

        choice = get_number("Pilih menu: ")

        if choice == 1:
            process_month_end()
        elif choice == 2:
            unblock_account()
        elif choice == 3:
            bank_report()
        elif choice == 0:
            break
        else:
            print("Pilihan tidak tersedia.")


def process_month_end():
    print("\n========== PROSES AKHIR BULAN ==========")

    if not accounts:
        print("Belum ada rekening untuk diproses.")
        return

    for account in accounts:
        balance = account[3]
        account_type = account[4]

        if account_type == "Silver":
            interest = balance * 5 // 1000 if balance >= 1000000 else 0
            monthly_fee = 5000
        else:
            if balance >= 10000000:
                interest = balance * 1 // 100
            else:
                interest = balance * 5 // 1000
            monthly_fee = 10000

        account[3] += interest
        add_transaction(account[0], "BUNGA", interest, account[3])

        account[3] = max(0, account[3] - monthly_fee)
        add_transaction(account[0], "ADMIN", monthly_fee, account[3])

        account[6] = 0

        print(
            "{} {} | Bunga {} | Admin -{} | Saldo {}".format(
                account[0],
                account[1],
                format_rupiah(interest),
                format_rupiah(monthly_fee),
                format_rupiah(account[3])
            )
        )


def unblock_account():
    print("\n========== BUKA BLOKIR REKENING ==========")
    acc_no = get_number("Nomor rekening: ")
    account = find_account(acc_no)

    if account is None:
        print("Rekening tidak ditemukan.")
        return

    if not account[5]:
        print("Rekening tersebut tidak sedang diblokir.")
        return

    account[5] = False
    attempt = get_login_attempt(acc_no)
    attempt[1] = 0
    print("Rekening", acc_no, "berhasil dibuka blokirnya.")


def bank_report():
    print("\n================ REKAP BANK ================")

    if not accounts:
        print("Belum ada data rekening.")
        print("Total saldo bank: Rp0")
        print("Belum ada transaksi.")
        return

    print("{:<8} {:<15} {:<10} {:>15} {:<10}".format(
        "Nomor", "Nama", "Jenis", "Saldo", "Status"
    ))
    print("-" * 65)

    total_balance = 0
    for account in accounts:
        status = "Blokir" if account[5] else "Aktif"
        total_balance += account[3]
        print("{:<8} {:<15} {:<10} {:>15} {:<10}".format(
            account[0],
            account[1],
            account[4],
            format_rupiah(account[3]),
            status
        ))

    print("-" * 65)
    print("Total saldo bank:", format_rupiah(total_balance))

    withdraw_count = 0
    deposit_count = 0
    transfer_count = 0

    for trx in transactions:
        if trx[2] == "TARIK":
            withdraw_count += 1
        elif trx[2] == "SETOR":
            deposit_count += 1
        elif trx[2] == "TRANSFER KELUAR":
            transfer_count += 1

    print("\nJumlah transaksi:")
    print("Tarik tunai :", withdraw_count)
    print("Setor tunai :", deposit_count)
    print("Transfer    :", transfer_count)

    richest_account = accounts[0]
    for account in accounts:
        if account[3] > richest_account[3]:
            richest_account = account

    print(
        "Saldo terbesar: {} ({})".format(
            richest_account[1],
            format_rupiah(richest_account[3])
        )
    )

def main():
    while True:
        show_main_menu()
        choice = get_number("Pilih menu: ")

        if choice == 1:
            account = login()
            if account is not None:
                customer_menu(account)
        elif choice == 2:
            open_account()
        elif choice == 3:
            admin_menu()
        elif choice == 0:
            print("Terima kasih telah menggunakan Bank Mini.")
            break
        else:
            print("Pilihan tidak tersedia. Silakan pilih kembali.")


if __name__ == "__main__":
    main()
