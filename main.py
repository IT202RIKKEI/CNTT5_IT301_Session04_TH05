"""Chương trình menu dòng lệnh lịch sử ví ZaloPay. Chạy: python main.py"""
from vi_dien_tu import (
    RECURSION_SAFE,
    make_txs,
    make_big_txs,
    money,
    balance,
    largest_spend,
    add_tx,
    benchmark,
    recursion_fails,
)

SIZES = (200, 400, 800)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== ZALOPAY - LỊCH SỬ VÍ =====")
    print("1. Xem số dư và khoản chi lớn nhất")
    print("2. Nạp hoặc chi")
    print("3. Nạp lịch sử dài (giả lập)")
    print("4. Đo đệ quy và vòng lặp")
    print("5. Thoát")


def summary(txs):
    """Chức năng 1: in "Số dư: <tiền> (tính bằng <cách>, <n> giao dịch)" và khoản chi lớn nhất."""
    total_balance, method = balance(txs)
    count = len(txs)
    print(
        f"Số dư: {money(total_balance)} (tính bằng {method}, {count} giao dịch)")

    if count <= RECURSION_SAFE:
        top_spend = largest_spend(txs)
        if top_spend is None:
            print("Khoản chi lớn nhất: chưa có khoản chi nào.")
        else:
            print(f"Khoản chi lớn nhất: {top_spend[0]} {money(top_spend[2])}")


def benchmark_menu():
    """Chức năng 4: bảng thời gian với n = 200, 400, 800 và kết quả thử đệ quy với 5.000 giao dịch."""
    print("n | đệ quy (ms) | vòng lặp (ms)")
    for n, rec_ms, loop_ms in benchmark(SIZES):
        print(f"{n} | {rec_ms:.3f} | {loop_ms:.3f}")

    failed = recursion_fails(5000)
    status = "gặp RecursionError" if failed else "chạy được"
    print(f"Đệ quy với 5000 giao dịch: {status}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    txs = make_txs()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        try:
            if choice == "1":
                summary(txs)

            elif choice == "2":
                kind_text = input("Loại (NAP/CHI): ")
                amount_text = input("Số tiền (đồng): ")
                new_tx = add_tx(txs, kind_text, amount_text)
                current_balance, _ = balance(txs)
                print(f"Đã ghi {new_tx[0]}. Số dư: {money(current_balance)}")

            elif choice == "3":
                txs.extend(make_big_txs(20000))
                print(
                    f"Đã nạp thêm 20.000 giao dịch. Tổng hiện tại: {len(txs)} giao dịch.")

            elif choice == "4":
                benchmark_menu()

            elif choice == "5":
                print("Tạm biệt!")
                break

            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")

        except ValueError as err:
            print(f"Lỗi: {err}")


if __name__ == "__main__":
    main()
