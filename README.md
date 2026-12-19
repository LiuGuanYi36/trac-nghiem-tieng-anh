# Chương trình trả lời câu hỏi trắc nghiệm tiếng Anh

Đồ án cuối kỳ học phần **Nhập môn lập trình** – Đề tài 9 – Trường Đại học Lạc Hồng.
Nhóm **Chạm Cỏ** (Nhóm 2), lớp 26CT112. Giảng viên hướng dẫn: Đoàn Thiện Minh, Lê Minh Nhật.

Chương trình Python chạy trên cửa sổ dòng lệnh, giúp người dùng ôn từ vựng tiếng Anh bằng câu hỏi trắc nghiệm:

1. **Trắc nghiệm tiếng Việt** – hiện từ tiếng Việt, chọn nghĩa tiếng Anh đúng.
2. **Trắc nghiệm tiếng Anh** – hiện từ tiếng Anh, chọn nghĩa tiếng Việt đúng.

Mỗi lượt có 10 câu về 10 từ khác nhau, mỗi câu 4 phương án A, B, C, D. Trả lời đúng một câu được 1 điểm.
Hết 10 câu, chương trình in tổng điểm cùng danh sách các câu trả lời sai rồi thoát.

## Cách chạy

Cần Python 3 (không cần cài thêm thư viện).

```bash
python src/trac_nghiem.py
```

## Cấu trúc thư mục

```
src/trac_nghiem.py      Mã nguồn chương trình
tests/kiem_thu.py       Script kiểm thử tự động (19 test case, 2.000 lượt chạy mô phỏng)
docs/                   Báo cáo Word, slide, bảng phân công, bảng khảo sát, bảng kiểm thử, video demo
docs/luu-do/            Lưu đồ thuật toán, sơ đồ cấu trúc và sơ đồ use case (PNG 300 dpi)
docs/minh-chung-kiem-thu/  Ảnh chụp terminal minh chứng kiểm thử (Phụ lục D của báo cáo)
```

## Kiểm thử

```bash
cd tests
python kiem_thu.py
```

Script nạp file chương trình, thay `input`/`print` bằng hàm giả lập để tự trả lời và ghi kết quả ra `ketqua_kiemthu.json`.
Kết quả vòng 2 (sau khi sửa mã nguồn): **19/19 test case đạt**; 2.000 lượt chạy đều có 10 từ khác nhau và 4 phương án hợp lệ.
Script dùng seed cố định (`SEED = 2026`) nên chạy lại cho đúng các con số trong báo cáo, và in bảng Đạt/Không đạt của 19 test case ra màn hình.
Chi tiết ở `docs/Bang kiem thu cac tinh nang.xlsx`; ảnh minh chứng ở `docs/minh-chung-kiem-thu/`.

## Thành viên

| Thành viên | Công việc |
|---|---|
| Vũ Đức Thanh (nhóm trưởng) | Khảo sát, quay video, viết code |
| Trương Tuấn Phong | Kho từ vựng, kiểm thử, báo cáo Word |
| Cao Quốc Nhật | Lưu đồ, bảng kiểm thử tính năng |
| Hoàng Vinh Quang | Bảng phân công, thuyết trình |
| Mai Ngọc Minh Thư | Slide, báo cáo, viết code |
