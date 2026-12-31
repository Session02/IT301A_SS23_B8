import re
import runpy
from pathlib import Path

import kiem_tra_tac_dung_phu as kt
from kiem_tra_tac_dung_phu import check_input, ai_merge


def test_kich_ban_cua_de(capsys):
    runpy.run_path(str(Path(kt.__file__)), run_name="__main__")
    assert capsys.readouterr().out.splitlines() == [
        "total      : giữ nguyên dữ liệu",
        "ai_cheapest: sửa tham số thứ 1: [30, 10, 20] → [10, 20, 30]",
        "ai_merge   : sửa tham số thứ 1: [101, 102] → [101, 102, 201]",
        "ai_merge   : giữ nguyên dữ liệu",
        "ai_restock : sửa tham số thứ 1: {'SP01': 5} → {'SP01': 5, 'SP02': 3}",
        "ai_first   : giữ nguyên dữ liệu (hàm báo IndexError)",
    ]


def test_ban_chup_doc_lap_voi_tham_so():
    prices = [30, 10, 20]
    result = check_input(kt.ai_cheapest, (prices, 2))
    assert result.startswith("sửa tham số thứ 1: [30, 10, 20]")     # bản chụp giữ nguyên giá trị cũ
    assert prices == [10, 20, 30]                                    # dữ liệu thật đã bị hàm sửa


def test_tham_so_thu_hai_va_ca_hai_tham_so():
    def edit_second(a, b):
        b.append(1)
    def edit_both(a, b):
        a.append(1)
        b.append(2)
    assert check_input(edit_second, ([], [])) == "sửa tham số thứ 2: [] → [1]"
    assert check_input(edit_both, ([], [])) == "sửa tham số thứ 1: [] → [1]"     # chỉ báo tham số đầu tiên


def test_khong_tham_so_va_tham_so_khong_phai_list():
    assert check_input(lambda: 1, ()) == "giữ nguyên dữ liệu"
    assert check_input(lambda x, s, t: None, (5, "abc", (1, 2))) == "giữ nguyên dữ liệu"


def test_ham_bao_loi_van_kiem_tra_du_lieu():
    def edit_then_fail(items):
        items.append(1)
        return items[10]
    assert check_input(edit_then_fail, ([5],)) == "sửa tham số thứ 1: [5] → [5, 1] (hàm báo IndexError)"
    def fail_only(data):
        raise ValueError("x")
    assert check_input(fail_only, ([1],)) == "giữ nguyên dữ liệu (hàm báo ValueError)"


def test_sua_roi_tra_lai_nhu_cu_va_hai_tham_so_giu_nguyen():
    def edit_and_undo(a):
        a.append(1)
        a.pop()
    assert check_input(edit_and_undo, ([1, 2],)) == "giữ nguyên dữ liệu"
    assert check_input(lambda a, b: None, ([1], {"x": 1})) == "giữ nguyên dữ liệu"   # xét hết mọi tham số


def test_khong_dung_copy_va_dem_tu_1():
    source = Path(kt.__file__).read_text(encoding="utf-8")
    code = "\n".join(line.split("#")[0] for line in source.splitlines())
    assert not re.search(r"\bimport copy\b|from copy|deepcopy|\.copy\(", code)
    assert check_input(ai_merge, ([1], [2])).startswith("sửa tham số thứ 1:")
