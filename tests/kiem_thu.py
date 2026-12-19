"""Kiểm thử hộp đen chương trình của nhóm (src/trac_nghiem.py) - không sửa mã nguồn.

Thay input/print trong module bằng hàm giả lập để nhập liệu tự động và ghi lại đầu ra.
"""
import importlib.util
import json
import os
import random
import re
import signal
import subprocess
import sys
import time
from collections import Counter

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "trac_nghiem.py")
OUT = sys.argv[2] if len(sys.argv) > 2 else "ketqua_kiemthu.json"
LABELS = ["A", "B", "C", "D"]
SEED = 2026  # seed cố định: chạy lại script cho đúng các con số như trong báo cáo
RE_CAU = re.compile(r"^Câu (\d+)/10: Nghĩa của từ '(.+)' là gì\?$")
RE_PA = re.compile(r"^  ([ABCD])\. (.+)$")


def nap_module():
    spec = importlib.util.spec_from_file_location("trac_nghiem", SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PhienChay:
    """Một lần chạy main() với dữ liệu nhập tự động."""

    def __init__(self, mod, menu, chien_luoc):
        self.mod = mod
        self.menu = list(menu)
        self.chien_luoc = chien_luoc
        self.dong = []          # toàn bộ đầu ra (kèm dữ liệu nhập)
        self.cau = []           # thông tin từng câu hỏi
        self.loi_nhap = 0
        self.che_do = None

    def p(self, *args, sep=" ", end="\n", **_):
        text = sep.join(str(a) for a in args) + end
        for d in text.split("\n")[:-1] if text.endswith("\n") else text.split("\n"):
            self.dong.append(d)

    def i(self, prompt=""):
        if prompt.startswith("Chọn chức năng"):
            gia_tri = self.menu.pop(0)
        else:
            # tìm câu hỏi đang hiển thị gần nhất
            for k in range(len(self.dong) - 1, -1, -1):
                m = RE_CAU.match(self.dong[k])
                if m:
                    break
            idx, tu = int(m.group(1)), m.group(2)
            pa = []
            for d in self.dong[k + 1:k + 5]:
                mm = RE_PA.match(d)
                pa.append(mm.group(2))
            if self.che_do is None:
                self.che_do = 1 if any("CHẾ ĐỘ 1" in d for d in self.dong) else 2
            tu_dien = {vi: en for en, vi in self.mod.VOCABULARY} if self.che_do == 1 else dict(self.mod.VOCABULARY)
            dung = tu_dien[tu]
            if not self.cau or self.cau[-1]["idx"] != idx:
                self.cau.append({"idx": idx, "tu": tu, "pa": pa, "dung": dung,
                                 "vi_tri": LABELS[pa.index(dung)], "lan": 0})
            c = self.cau[-1]
            c["lan"] += 1
            gia_tri = self.chien_luoc(c)
        self.dong.append(prompt + gia_tri)
        return gia_tri

    def chay(self):
        self.mod.print = self.p
        self.mod.input = self.i
        self.mod.main()
        return self


def dung_het(c):
    return c["vi_tri"]


def sai_het(c):
    return LABELS[(LABELS.index(c["vi_tri"]) + 1) % 4]


def ket_qua_diem(dong):
    for d in dong:
        m = re.search(r"Tổng điểm của bạn: (\d+)/10", d)
        if m:
            return int(m.group(1))
    return None


def so_dong_sai(dong):
    return [d for d in dong if d.startswith("- Câu ")]


def main():
    random.seed(SEED)
    mod = nap_module()
    goc = list(mod.VOCABULARY)
    kq = {}

    def reset():
        mod.VOCABULARY = list(goc)

    # TC01-02: chọn chức năng 1 / 2
    for so in ("1", "2"):
        reset()
        ph = PhienChay(mod, [so], dung_het).chay()
        kq[f"menu_{so}"] = {"tieu_de": [d for d in ph.dong if "CHẾ ĐỘ" in d], "so_cau": len(ph.cau)}

    # TC03-06: menu nhập sai rồi nhập đúng
    for sai in ("3", "", "abc", "0"):
        reset()
        ph = PhienChay(mod, [sai, "1"], dung_het).chay()
        kq[f"menu_sai_{sai!r}"] = {
            "canh_bao": sum(1 for d in ph.dong if d == "Vui lòng chỉ nhập 1 hoặc 2!"),
            "vao_che_do": any("CHẾ ĐỘ 1" in d for d in ph.dong)}
    reset()
    ph = PhienChay(mod, ["  2  "], dung_het).chay()
    kq["menu_khoang_trang"] = {"vao_che_do_2": any("CHẾ ĐỘ 2" in d for d in ph.dong)}

    # TC07-12: nhập đáp án dạng khác nhau
    def chu_thuong(c):
        return c["vi_tri"].lower()

    def khoang_trang(c):
        return "  " + c["vi_tri"].lower() + "  "

    for ten, cl in (("chu_thuong", chu_thuong), ("khoang_trang", khoang_trang)):
        reset()
        ph = PhienChay(mod, ["1"], cl).chay()
        kq[ten] = {"diem": ket_qua_diem(ph.dong), "loi": sum("không hợp lệ" in d for d in ph.dong)}

    for ten, gia_tri_sai in (("E", "E"), ("rong", ""), ("AB", "AB"), ("so_1", "1"), ("dau_cham", "A.")):
        reset()

        def cl(c, gs=gia_tri_sai):
            return gs if c["lan"] == 1 else c["vi_tri"]

        ph = PhienChay(mod, ["2"], cl).chay()
        kq[f"dap_an_sai_{ten}"] = {
            "canh_bao": sum(1 for d in ph.dong if d.startswith("Lựa chọn không hợp lệ!")),
            "diem": ket_qua_diem(ph.dong), "so_cau": len(ph.cau)}

    # TC13-15: chấm điểm
    reset()
    ph = PhienChay(mod, ["1"], dung_het).chay()
    kq["dung_10"] = {"diem": ket_qua_diem(ph.dong), "sai": len(so_dong_sai(ph.dong)),
                     "xuat_sac": any("Xuất sắc!" in d for d in ph.dong),
                     "ket_thuc": ph.dong[-1]}
    reset()
    ph = PhienChay(mod, ["2"], sai_het).chay()
    kq["sai_10"] = {"diem": ket_qua_diem(ph.dong), "sai": len(so_dong_sai(ph.dong))}
    reset()

    def tam_dung(c):
        return sai_het(c) if c["idx"] in (3, 7) else dung_het(c)

    ph = PhienChay(mod, ["1"], tam_dung).chay()
    kq["dung_8"] = {"diem": ket_qua_diem(ph.dong), "dong_sai": so_dong_sai(ph.dong),
                    "transcript": ph.dong}

    # TC17-19: chạy tự động nhiều lượt
    reset()
    so_luot = 1000
    khong_trung = 0
    cau_hop_le = 0
    tong_cau = 0
    vi_tri = Counter()
    bat_dau = time.perf_counter()
    for che_do in ("1", "2"):
        for _ in range(so_luot):
            ph = PhienChay(mod, [che_do], dung_het).chay()
            tu_hoi = [c["tu"] for c in ph.cau]
            khong_trung += (len(set(tu_hoi)) == 10 and len(tu_hoi) == 10)
            for c in ph.cau:
                tong_cau += 1
                cau_hop_le += (len(c["pa"]) == 4 and len(set(c["pa"])) == 4 and c["dung"] in c["pa"])
                vi_tri[c["vi_tri"]] += 1
    thoi_gian = time.perf_counter() - bat_dau
    kq["tu_dong"] = {"so_luot": 2 * so_luot, "khong_trung": khong_trung, "tong_cau": tong_cau,
                     "cau_hop_le": cau_hop_le, "vi_tri": dict(sorted(vi_tri.items())),
                     "ms_moi_luot": round(thoi_gian / (2 * so_luot) * 1000, 3)}

    # TC21-22: kích thước kho từ vựng
    mod.VOCABULARY = goc[:9]
    try:
        ph = PhienChay(mod, ["1"], dung_het).chay()
        kq["kho_9_tu"] = "không lỗi; đầu ra: " + " | ".join(d for d in ph.dong if d.strip())
    except Exception as e:  # noqa: BLE001
        kq["kho_9_tu"] = f"{type(e).__name__}: {e}"
    mod.VOCABULARY = goc[:10]
    try:
        ph = PhienChay(mod, ["1"], dung_het).chay()
        kq["kho_10_tu"] = f"chạy bình thường, điểm {ket_qua_diem(ph.dong)}/10"
    except Exception as e:  # noqa: BLE001
        kq["kho_10_tu"] = f"{type(e).__name__}: {e}"
    reset()

    # TC20: EOF và Ctrl+C khi đang chờ nhập (chạy tiến trình thật)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-I", SRC], input="", capture_output=True, text=True, env=env)
    kq["eof"] = {"stderr": r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "",
                 "stdout_cuoi": r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "", "ma_thoat": r.returncode}
    p = subprocess.Popen([sys.executable, "-I", SRC], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, env=env)
    p.stdin.write("1\n")
    p.stdin.flush()
    time.sleep(0.8)
    p.send_signal(signal.SIGINT)
    out, err = p.communicate(timeout=5)
    kq["ctrl_c"] = {"stderr": err.strip().splitlines()[-1] if err.strip() else "",
                    "stdout_cuoi": out.strip().splitlines()[-1] if out.strip() else "", "ma_thoat": p.returncode}

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)
    in_tong_hop(kq)


def in_tong_hop(kq):
    """In bảng Đạt/Không đạt của 19 test case ra màn hình."""
    td = kq["tu_dong"]
    tong_vt = sum(td["vi_tri"].values())
    dung8 = kq["dung_8"]
    def thoat_em(r):
        return r["stderr"] == "" and "Tạm biệt" in r["stdout_cuoi"]
    def ghi_chu_loi(r):
        return r["stderr"] or r["stdout_cuoi"]
    tc = [
        ("TC01", "Chọn chức năng 1", kq["menu_1"]["so_cau"] == 10, ""),
        ("TC02", "Chọn chức năng 2", kq["menu_2"]["so_cau"] == 10, ""),
        ("TC03", "Nhập 3 ở menu rồi nhập 1", kq["menu_sai_'3'"]["canh_bao"] == 1, ""),
        ("TC04", "Nhập rỗng / abc / 0 ở menu",
         all(kq[f"menu_sai_{k}"]["canh_bao"] == 1 for k in ("''", "'abc'", "'0'")), ""),
        ("TC05", "Nhập '  2  ' (có khoảng trắng)", kq["menu_khoang_trang"]["vao_che_do_2"], ""),
        ("TC06", "Đáp án chữ thường a-d", kq["chu_thuong"]["diem"] == 10, ""),
        ("TC07", "Đáp án '  c  ' (có khoảng trắng)", kq["khoang_trang"]["diem"] == 10, ""),
        ("TC08", "Đáp án E / rỗng / AB / 1 / A.",
         all(kq[f"dap_an_sai_{k}"]["canh_bao"] == 10 and kq[f"dap_an_sai_{k}"]["so_cau"] == 10
             for k in ("E", "rong", "AB", "so_1", "dau_cham")), ""),
        ("TC09", "Đúng cả 10 câu", kq["dung_10"]["diem"] == 10 and kq["dung_10"]["xuat_sac"], ""),
        ("TC10", "Sai cả 10 câu", kq["sai_10"]["diem"] == 0 and kq["sai_10"]["sai"] == 10, ""),
        ("TC11", "Sai câu 3 và 7", dung8["diem"] == 8 and len(dung8["dong_sai"]) == 2
         and dung8["dong_sai"][0].startswith("- Câu 3") and dung8["dong_sai"][1].startswith("- Câu 7"), ""),
        ("TC12", "Lời chào khi kết thúc", kq["dung_10"]["ket_thuc"] == "Chương trình kết thúc. Tạm biệt!", ""),
        ("TC13", f"{td['so_luot']} lượt: 10 từ khác nhau", td["khong_trung"] == td["so_luot"],
         f"{td['khong_trung']}/{td['so_luot']}"),
        ("TC14", f"{td['tong_cau']} câu: 4 phương án hợp lệ", td["cau_hop_le"] == td["tong_cau"],
         f"{td['cau_hop_le']}/{td['tong_cau']}"),
        ("TC15", "Vị trí đáp án đúng phân bố đều",
         all(0.22 <= v / tong_vt <= 0.28 for v in td["vi_tri"].values()),
         " ".join(f"{k}:{v / tong_vt:.1%}" for k, v in td["vi_tri"].items())),
        ("TC16", "Kho còn đúng 10 từ", kq["kho_10_tu"].startswith("chạy bình thường"), ""),
        ("TC17", "Kho còn 9 từ", kq["kho_9_tu"].startswith("không lỗi"),
         "" if kq["kho_9_tu"].startswith("không lỗi") else kq["kho_9_tu"]),
        ("TC18", "Bấm Ctrl+C khi đang chờ nhập", thoat_em(kq["ctrl_c"]),
         "" if thoat_em(kq["ctrl_c"]) else ghi_chu_loi(kq["ctrl_c"])),
        ("TC19", "Hết dữ liệu nhập (EOF)", thoat_em(kq["eof"]),
         "" if thoat_em(kq["eof"]) else ghi_chu_loi(kq["eof"])),
    ]
    print("KẾT QUẢ KIỂM THỬ:", os.path.basename(SRC))
    print("-" * 96)
    print(f"{'ID':<6}{'Nội dung kiểm thử':<38}{'Kết quả':<13}Ghi chú")
    print("-" * 96)
    for ma, ten, dat, ghi in tc:
        print(f"{ma:<6}{ten:<38}{'ĐẠT' if dat else 'KHÔNG ĐẠT':<13}{ghi[:39]}")
    print("-" * 96)
    so_dat = sum(1 for t in tc if t[2])
    print(f"TỔNG KẾT: {so_dat}/{len(tc)} test case đạt")


if __name__ == "__main__":
    main()
