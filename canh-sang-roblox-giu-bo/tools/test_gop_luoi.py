"""Test hàm gộp lưới (python -I -X utf8 -m pytest tools/plugin_canh/test_gop_luoi.py -q)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gop_luoi import gop, tach_hop_xoay, khoa_gop


def tam_giac(x0, khoa):
    # 1 tam giác, toạ độ thế giới
    return dict(khoa=khoa, W=[(x0, 0, 0), (x0 + 1, 0, 0), (x0, 1, 0)], N=[(0, 0, 1)] * 3, U=[(0, 0), (1, 0), (0, 1)], I=[0, 1, 2])


def test_cung_khoa_gop_mot_cum():
    c = gop([tam_giac(0, 'a'), tam_giac(5, 'a')])
    assert len(c) == 1
    k = c[0]
    assert k['khoa'] == 'a' and k['nv'] == 6 and k['nt'] == 2
    assert k['I'] == [0, 1, 2, 3, 4, 5]          # chỉ số khối 2 dời theo số đỉnh khối 1
    assert k['tam'] == (3.0, 0.5, 0.0)           # tâm hộp bao thế giới
    assert k['P'][0:3] == [-3.0, -0.5, 0.0]       # đỉnh tính từ tâm


def test_khac_khoa_tach_cum():
    c = gop([tam_giac(0, 'a'), tam_giac(5, 'b')])
    assert sorted(x['khoa'] for x in c) == ['a', 'b']


def test_qua_tran_tam_giac_tach_cum_moi():
    c = gop([tam_giac(i, 'a') for i in range(5)], tran_tg=2)
    assert [x['nt'] for x in c] == [2, 2, 1]
    assert all(x['I'][0] == 0 for x in c)         # mỗi cụm đánh chỉ số lại từ 0


def test_hash_on_dinh():
    a = gop([tam_giac(0, 'a')])[0]['hash']; b = gop([tam_giac(7, 'a')])[0]['hash']
    to = tam_giac(0, 'a'); to['W'] = [(0, 0, 0), (2, 0, 0), (0, 2, 0)]
    c = gop([to])[0]['hash']
    assert a == b      # chỉ tịnh tiến -> cùng lưới, dùng lại asset
    assert a != c      # hình khác -> asset khác


def test_tach_hop_xoay():
    # ma trận cột chính: quay 90° quanh Y, tịnh tiến (1,2,3); hộp cục bộ 2x4x6
    M = [0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 2, 3, 1]
    P = [-1, -2, -3, 1, 2, 3]
    cf, r9, size = tach_hop_xoay(M, P)
    assert cf == [1, 2, 3] and size == [2, 4, 6]
    assert r9 == [0, 0, 1, 0, 1, 0, -1, 0, 0]     # hàng chính, như CFrame.new(x,y,z, R00..R22)


def test_khoa_nhuom_cung_anh_khac_mau_khac_khoa():
    a = khoa_gop('go_ab12', 'ff0000', 'go', False, False, True)
    b = khoa_gop('go_ab12', '00ff00', 'go', False, False, True)
    assert a != b
    assert a == khoa_gop('go_ab12', 'ff0000', 'go', False, False, True)


def test_khoa_nhuom_tach_theo_alpha_hai_mat():
    g = khoa_gop('x', 'aa0000', '', False, False, True)
    assert khoa_gop('x', 'aa0000', '', True, False, True) != g
    assert khoa_gop('x', 'aa0000', '', False, True, True) != g


def test_khoa_khong_nhuom_giu_hanh_vi_cu():
    # có texture: bỏ qua màu (màu đã nhân vào ảnh)
    assert khoa_gop('tex_1', 'ff0000', 'go', False, False, False) == 'tex_1'
    assert khoa_gop('tex_1', '00ff00', 'go', True, True, False) == 'tex_1_a_2'
    # không texture: m_<màu>_<vl>
    assert khoa_gop(None, 'ff0000', 'go', False, False, False) == 'm_ff0000_go'
    assert khoa_gop(None, 'ff0000', 'go', True, False, True) == 'm_ff0000_go_a'   # không ảnh thì nhuộm không áp
