import random

# Kho từ vựng mẫu (Tiếng Anh, Tiếng Việt) - Có thể thêm thoải mái (tối thiểu 10 từ)
VOCABULARY = [
    ("Apple", "Quả táo"),
    ("Book", "Quyển sách"),
    ("Computer", "Máy tính"),
    ("Developer", "Lập trình viên"),
    ("Environment", "Môi trường"),
    ("Future", "Tương lai"),
    ("Knowledge", "Kiến thức"),
    ("Language", "Ngôn ngữ"),
    ("Memory", "Bộ nhớ"),
    ("Network", "Mạng lưới"),
    ("Opportunity", "Cơ hội"),
    ("Algorithm", "Thuật toán"),
    ("Security", "Bảo mật"),
    ("Technology", "Công nghệ"),
    ("University", "Trường đại học"),
]

def run_quiz(mode):
    score = 0
    wrong_answers = []
    # Lấy ngẫu nhiên 10 từ không trùng lặp trong kho từ vựng
    questions = random.sample(VOCABULARY, 10)
    labels = ["A", "B", "C", "D"]

    print("\n" + "=" * 45)
    if mode == 1:
        print("CHẾ ĐỘ 1: TRẮC NGHIỆM TIẾNG VIỆT -> TIẾNG ANH")
    else:
        print("CHẾ ĐỘ 2: TRẮC NGHIỆM TIẾNG ANH -> TIẾNG VIỆT")
    print("=" * 45)

    for idx, (en_word, vi_word) in enumerate(questions, start=1):
        # Xác định từ hỏi và đáp án đúng dựa theo chế độ
        if mode == 1:
            question_text = vi_word
            correct_text = en_word
            other_choices = [en for en, vi in VOCABULARY if en != en_word]
        else:
            question_text = en_word
            correct_text = vi_word
            other_choices = [vi for en, vi in VOCABULARY if vi != vi_word]

        # Lấy ngẫu nhiên 3 đáp án nhiễu + 1 đáp án đúng rồi xáo trộn
        options = random.sample(other_choices, 3) + [correct_text]
        random.shuffle(options)

        print(f"\nCâu {idx}/10: Nghĩa của từ '{question_text}' là gì?")
        for label, option in zip(labels, options):
            print(f"  {label}. {option}")

        # Nhận và kiểm tra dữ liệu nhập vào
        while True:
            user_choice = input("Nhập đáp án của bạn (A/B/C/D): ").strip().upper()
            if user_choice in labels:
                break
            print("Lựa chọn không hợp lệ! Vui lòng chỉ nhập A, B, C hoặc D.")

        selected_text = options[labels.index(user_choice)]

        if selected_text == correct_text:
            print("-> Chính xác! (+1 điểm)")
            score += 1
        else:
            print(f"-> Sai rồi! Đáp án đúng là: {correct_text}")
            wrong_answers.append({
                "cau": idx,
                "tu_hoi": question_text,
                "chon_sai": f"{user_choice}. {selected_text}",
                "dap_an_dung": correct_text
            })

    # In kết quả tổng kết và thoát chương trình
    print("\n" + "=" * 45)
    print(f"HOÀN THÀNH! Tổng điểm của bạn: {score}/10 điểm")
    print("=" * 45)

    if wrong_answers:
        print("\nDanh sách các câu bạn đã trả lời sai:")
        for item in wrong_answers:
            print(f"- Câu {item['cau']} ({item['tu_hoi']}): "
                  f"Bạn chọn [{item['chon_sai']}] | Đáp án đúng: [{item['dap_an_dung']}]")
    else:
        print("\nXuất sắc! Bạn không trả lời sai câu nào.")

    print("\nChương trình kết thúc. Tạm biệt!")

def main():
    # Kiểm tra kho từ vựng trước khi bắt đầu (cần ít nhất 10 từ để tạo 10 câu)
    if len(VOCABULARY) < 10:
        print("Kho từ vựng cần ít nhất 10 từ. Vui lòng bổ sung thêm từ!")
        return

    print("=== CHƯƠNG TRÌNH HỌC TỪ VỰNG TIẾNG ANH ===")
    print("1. Trắc nghiệm tiếng Việt (Hỏi tiếng Việt - Chọn tiếng Anh)")
    print("2. Trắc nghiệm tiếng Anh (Hỏi tiếng Anh - Chọn tiếng Việt)")

    while True:
        choice = input("Chọn chức năng (1 hoặc 2): ").strip()
        if choice in ("1", "2"):
            run_quiz(int(choice))
            break
        print("Vui lòng chỉ nhập 1 hoặc 2!")

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Người dùng bấm Ctrl+C hoặc hết dữ liệu nhập: thoát êm, không in lỗi
        print("\nĐã thoát chương trình. Tạm biệt!")