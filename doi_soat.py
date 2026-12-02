"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = str(code_text).strip().upper()
    if len(code) < 6 or not code.startswith("VP") or not code[2:].isdigit():
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    for transaction in book:
        if str(transaction[0]).strip().upper() == code:
            raise ValueError(f"Mã {code} đã có trong sổ")
    text = str(amount_text).strip()
    if not text.isascii() or not text.isdigit() or int(text) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    transaction = [code, int(text)]
    book.append(transaction)
    return transaction


def summary(book):
    """(số giao dịch, tổng tiền)."""
    total = 0
    for transaction in book:
        total += transaction[1]
    return len(book), total


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_system = []
    only_bank = []
    mismatched = []
    for system_tx in system:
        code = system_tx[0]
        found = None
        for bank_tx in bank:
            if bank_tx[0] == code:
                found = bank_tx[1]
                break
        if found is None:
            only_system.append(code)
        elif found != system_tx[1]:
            mismatched.append((code, system_tx[1], found))
    for bank_tx in bank:
        code = bank_tx[0]
        found = False
        for system_tx in system:
            if system_tx[0] == code:
                found = True
                break
        if not found:
            only_bank.append(code)
    only_system.sort()
    only_bank.sort()
    mismatched.sort(key=lambda row: row[0])
    return only_system, only_bank, mismatched


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    bank_map = {}
    system_map = {}
    for code, amount in bank:
        bank_map[code] = amount
    for code, amount in system:
        system_map[code] = amount
    only_system = sorted(code for code in system_map if code not in bank_map)
    only_bank = sorted(code for code in bank_map if code not in system_map)
    mismatched = sorted((code, system_map[code], bank_map[code]) for code in system_map
                        if code in bank_map and system_map[code] != bank_map[code])
    return only_system, only_bank, mismatched


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        time_v1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number) * 1000 / number
        time_v2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number) * 1000 / number
        rows.append((n, time_v1, time_v2))
    return rows
