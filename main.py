"""Chương trình menu dòng lệnh lịch sử ví ZaloPay. Chạy: python main.py"""
from vi_dien_tu import make_txs, make_big_txs, money, net_loop, balance, largest_spend, add_tx, benchmark, recursion_fails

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
    amount, method = balance(txs)
    print("Số dư: " + money(amount) + " (tính bằng " + method + ", " + str(len(txs)) + " giao dịch)")
    if len(txs) <= 500:
        spend = largest_spend(txs)
        if spend is not None:
            print("Khoản chi lớn nhất: " + spend[0] + " " + money(spend[2]))


def benchmark_menu():
    """Chức năng 4: bảng thời gian với n = 200, 400, 800 và kết quả thử đệ quy với 5.000 giao dịch."""
    print("n | đệ quy (ms) | vòng lặp (ms)")
    for n, ms_rec, ms_loop in benchmark(SIZES):
        print("%d | %.3f | %.3f" % (n, ms_rec, ms_loop))
    if recursion_fails(5000):
        print("Đệ quy với 5000 giao dịch: gặp RecursionError")
    else:
        print("Đệ quy với 5000 giao dịch: chạy được")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    txs = make_txs()  
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            summary(txs)
        elif choice == "2":
            kind_text = input("Loại (NAP/CHI): ")
            amount_text = input("Số tiền (đồng): ")
            try:
                tx = add_tx(txs, kind_text, amount_text)
                print("Đã ghi " + tx[0] + ". Số dư: " + money(net_loop(txs)))
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "3":
            need = 20006 - len(txs)
            txs = txs + make_big_txs(need)
            print("Đã nạp lịch sử " + str(len(txs)) + " giao dịch.")
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã đăng xuất ví. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
