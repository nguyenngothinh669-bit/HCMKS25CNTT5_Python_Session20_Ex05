import unittest

from main import calc_actual_withdrawal

class TestEsportsFantasyLeague(unittest.TestCase):

    def test_withdrawal_fee_calculation_success(self):
        """Test Case 1: Nhập vào 100 token hợp lệ -> Hệ thống trừ 10% phí và trả về chuẩn xác 90.0"""
        self.assertEqual(calc_actual_withdrawal(100), 90.0)
        self.assertEqual(calc_actual_withdrawal(500), 450.0)

    def test_withdrawal_negative_amount_raises_error(self):
        """Test Case 2: Kiểm thử ném ngoại lệ ValueError khi người dùng cố tình hack luồng số âm"""
        with self.assertRaises(ValueError):
            calc_actual_withdrawal(-50)
            
    def test_withdrawal_zero_amount_raises_error(self):
        """Test Case thêm: Đảm bảo rút bằng 0 token cũng phải kích hoạt lỗi ném ra ngoại lệ dữ liệu"""
        with self.assertRaises(ValueError):
            calc_actual_withdrawal(0)

if __name__ == "__main__":
    unittest.main() 