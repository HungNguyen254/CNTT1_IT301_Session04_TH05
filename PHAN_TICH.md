# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng          | Dữ liệu nhập (kiểu)                    | Kết quả khi hợp lệ                                                                                                   | Thông báo trong các bẫy                                                                                                                                                       |
| ------------------ | -------------------------------------- | -------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- | --- |
| 1. Xem số dư       | không nhập (list txs)                  | `Số dư: <tiền> (tính bằng <đệ quy/vòng lặp>, <n> giao dịch)`; nếu n <= 500 in thêm `Khoản chi lớn nhất: <mã> <tiền>` | n = 100.000: dùng vòng lặp, xong trong 2 giây; không có CHI: không in dòng khoản chi                                                                                          |
| 2. Nạp/chi         | `kind_text` (str), `amount_text` (str) | `Đã ghi <mã>. Số dư: <tiền>`                                                                                         | sai loại: `Lỗi: Loại phải là NAP hoặc CHI`; tiền không nguyên dương: `Lỗi: Số tiền phải là số nguyên dương`; chi quá dư: `Lỗi: Số dư không đủ: còn <tiền>`; chi bằng dư: được |
| 3. Nạp lịch sử dài | không nhập                             | thêm make_big_txs(20000), in `Đã nạp lịch sử 20006 giao dịch.` (20006 = 6 cũ + 20000)                                | —                                                                                                                                                                             |
| 4. Đo              | không nhập                             | bảng n = 200, 400, 800; dòng `Đệ quy với 5000 giao dịch: gặp RecursionError`                                        | —   |
| 5. Thoát           | `5`                                    | in `Đã đăng xuất ví. Tạm biệt!` rồi dừng                                                                             | lựa chọn sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`                                                                                                           |

## 2. Luồng chương trình (mã giả)

```
txs = make_txs()
lặp vô hạn:
  in menu; ch = input()
  1: s, cách = balance(txs); in s, cách; nếu len(txs) <= 500: lt = largest_spend(txs); in lt
  2: kind = input("Loại (NAP/CHI): "); amount = input("Số tiền (đồng): ")
     thử add_tx; hợp lệ: thêm vào txs, in "Đã ghi..."; ValueError: in "Lỗi: <nội dung>"
  3: txs += make_big_txs(20000); in tổng số giao dịch
  4: bảng benchmark(SIZES); in kết quả recursion_fails(5000)
  5: in tạm biệt; dừng
  khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
mọi thao tác bọc trong try/except để chương trình không dừng vì lỗi.
```

## 3. Call stack của net_rec

Với 3 giao dịch (tầng trên cùng mới nhất, mỗi khung giữ txs và i riêng):

```
net_rec(txs, 3)  -> trả 0            (trường hợp cơ sở: hết list)
net_rec(txs, 2)  -> -35000 + 0
net_rec(txs, 1)  -> -45000 + (-35000)
net_rec(txs, 0)  -> 500000 + (-80000) = 411000      (kết quả cuối cùng)
```

Với n giao dịch: n + 1 khung cùng lúc trên stack → bộ nhớ phụ O(n). `sys.getrecursionlimit()` trên máy tôi: 1000, nên n = 5000 (5001 khung) vượt mức, gây `RecursionError`.

## 4. Đệ quy và vòng lặp

Phiên bản Python 3.x, Windows x64:

| n   | Đệ quy (ms) | Vòng lặp (ms) |
| --- | ----------- | ------------- |
| 200 | ~0.03       | ~0.01         |
| 400 | ~0.06       | ~0.02         |
| 800 | ~0.12       | ~0.03         |

| Tiêu chí                | Đệ quy                                          | Vòng lặp                    |
| ----------------------- | ----------------------------------------------- | --------------------------- |
| Thời gian               | chậm hơn ~3 lần (mỗi lần gọi tốn phí tạo khung) | nhanh, thân thiện CPU cache |
| Bộ nhớ phụ              | O(n) khung stack                                | O(1) chỉ một biến cộng dồn  |
| An toàn với lịch sử dài | n > ~1000 gây RecursionError                    | an toàn với mọi n           |

Vì sao không tăng giới hạn đệ quy: mức giới hạn là dải phủ của cả chương trình (menu, kiểm tra…), tăng cao dễ làm chương trình treo/crash cứng trình thông dịch thay vì báo lỗi đẹp; bộ nhớ vẫn tăng O(n); bản chất thuật toán vẫn O(n) stack nên vòng lặp O(1) là cách sửa đúng — chọn tự động theo `len(txs)` so với `RECURSION_SAFE`.
