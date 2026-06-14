import logging

logging.basicConfig(
    filename=' tournament_app.log',
    filemode='a',
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    level=logging.INFO
)
 
players_data = [
    {
        "player_id": "T101",
        "name": "Faker",
        "market_value": 5000,
        "fan_tokens": 1500,
        "match_points": 0,
        "form_multiplier": 1.0
    },
    {
        "player_id": "GEN01",
        "name": "Chovy",
        "market_value": 4800,
        "fan_tokens": 800,
        "match_points": 500,
        "form_multiplier": 1.2
    },
    {
        "player_id": "DRX01",
        "name": "Deft",
        "market_value": 3000,
        "fan_tokens": 0,
        "match_points": 0,
        "form_multiplier": 0.8
    }
]

def calc_actual_withdrawal(withdraw_amount: int) -> float:
    """
    Tính toán số token thực nhận sau khi khấu trừ 10% phí giao dịch.
    Ném lỗi ValueError nếu giá trị truyền vào không hợp lệ.
    """
    if withdraw_amount <= 0:
        raise ValueError("Số token rút phải là số nguyên dương.")
    return withdraw_amount * 0.9

def find_player_by_id(players: list, player_id: str) -> int | None:
    """
    Tìm kiếm tuyển thủ trong danh sách dựa trên ID đã chuẩn hóa.
    
    Returns:
        int: Vị trí index của tuyển thủ trong mảng nếu tìm thấy.
        None: Nếu không tồn tại tuyển thủ tương ứng.
    """
    sanitized_id = player_id.strip().upper()
    for index, player in enumerate(players):
        if player.get("player_id", "").strip().upper() == sanitized_id:
            return index
    return None

def display_market(players: list) -> None:
    """Hiển thị thông tin toàn bộ tuyển thủ trên sàn giao dịch ảo."""
    print("\n--- SÀN GIAO DỊCH TUYỂN THỦ ---")
    if not players:
        print("Sàn giao dịch hiện chưa có tuyển thủ nào.")
        return

    print(f"{'ID':<8} | {'Tên tuyển thủ':<15} | {'Giá trị':<12} | {'Fan Token':<10} | {'Điểm trận':<10} | {'Hệ số':<6} | Trạng thái đầu tư")
    print("-" * 110)

    for p in players:
        # Sử dụng .get() để phòng chống lỗi tràn viền KeyError dữ liệu API
        pid = p.get("player_id", "T999")
        name = p.get("name", "Unknown")
        mv = p.get("market_value", 0)
        tokens = p.get("fan_tokens", 0)
        points = p.get("match_points", 0)
        form = p.get("form_multiplier", 1.0)

        # Phân loại trạng thái đầu tư theo nghiệp vụ
        if tokens == 0:
            status = "Chưa có người đầu tư"
        elif tokens <= 1000:
            status = "Đang thu hút"
        else:
            status = "Tuyển thủ Hot"

        print(f"{pid:<8} | {name:<15} | {mv:<12,} | {tokens:<10,} | {points:<10,} | {form:<6.1f} | {status}")
        
    logging.info("User viewed the player market.")

def invest_tokens(players: list) -> None:
    """Thực hiện chức năng đầu tư thêm Fan Token vào tuyển thủ."""
    print("\n--- ĐẦU TƯ FAN TOKEN ---")
    pid = input("Nhập mã tuyển thủ: ")
    idx = find_player_by_id(players, pid)

    if idx is None:
        print("Không tìm thấy tuyển thủ!")
        logging.warning(f"Invest failed - Player {pid.strip().upper()} not found")
        return

    while True:
        try:
            token_input = input("Nhập số token muốn đầu tư: ").strip()
            tokens_to_add = int(token_input)
            if tokens_to_add <= 0:
                print("Số token phải là số nguyên dương. Vui lòng nhập lại.")
                continue
            break
        except ValueError:
            print("Số token phải là số nguyên dương. Vui lòng nhập lại.")
            logging.warning("Invalid token input while investing")

    # Lưu vết cập nhật
    players[idx]["fan_tokens"] = players[idx].get("fan_tokens", 0) + tokens_to_add
    p_name = players[idx].get("name", "Unknown")
    print(f"\nThành công: Đã đầu tư {tokens_to_add} token vào tuyển thủ {players[idx]['player_id']}.")
    print(f"Số Fan Token hiện tại của {p_name}: {players[idx]['fan_tokens']:,}")
    logging.info(f"Invested {tokens_to_add} tokens into {players[idx]['player_id']}")

def withdraw_tokens(players: list) -> None:
    """Thực hiện rút token khỏi tuyển thủ và thu 10% phí giao dịch."""
    print("\n--- RÚT VỐN FAN TOKEN ---")
    pid = input("Nhập mã tuyển thủ: ")
    idx = find_player_by_id(players, pid)

    if idx is None:
        print("Không tìm thấy tuyển thủ!")
        return

    current_tokens = players[idx].get("fan_tokens", 0)
    p_name = players[idx].get("name", "Unknown")

    while True:
        try:
            withdraw_input = input("Nhập số token muốn rút: ").strip()
            amount_to_withdraw = int(withdraw_input)
            if amount_to_withdraw <= 0:
                print("Số token rút phải là số nguyên dương. Vui lòng nhập lại.")
                continue
            break
        except ValueError:
            print("Số định dạng token rút không hợp lệ.")
            return

    # Bẫy 1 - Kiểm tra lỗi logic số dư tài khoản
    if amount_to_withdraw > current_tokens:
        print(f"\nKhông thể rút. Số token muốn rút vượt quá số Fan Token hiện có.")
        print(f"Fan Token hiện có của {p_name}: {current_tokens:,}")
        logging.warning("Withdraw failed - Amount exceeds current fan tokens")
        return

    # Tính toán doanh thu tài chính dựa trên hàm helper cô lập logic
    actual_received = calc_actual_withdrawal(amount_to_withdraw)
    fee = amount_to_withdraw * 0.1

    # Khấu trừ chính xác vào hệ thống cơ sở dữ liệu nền tảng
    players[idx]["fan_tokens"] = current_tokens - amount_to_withdraw

    print(f"\nThành công: Đã rút {amount_to_withdraw} token khỏi tuyển thủ {players[idx]['player_id']}.")
    print(f"Phí giao dịch 10%: {fee:.1f} token")
    print(f"Số token thực nhận về ví: {actual_received:.1f} token")
    print(f"Fan Token còn lại của {p_name}: {players[idx]['fan_tokens']:,}")
    logging.info(f"Withdrawn {amount_to_withdraw} tokens from {players[idx]['player_id']}. Actual received: {actual_received}")

def update_form(players: list) -> None:
    """Cập nhật hệ số phong độ thực tế của tuyển thủ dựa trên tuần thi đấu."""
    print("\n--- CẬP NHẬT HỆ SỐ PHONG ĐỘ ---")
    pid = input("Nhập mã tuyển thủ: ")
    idx = find_player_by_id(players, pid)

    if idx is None:
        print("Không tìm thấy tuyển thủ!")
        return

    p_name = players[idx].get("name", "Unknown")

    while True:
        try:
            form_input = input("Nhập hệ số phong độ mới (0.5 - 2.5): ").strip()
            new_form = float(form_input)
            if not (0.5 <= new_form <= 2.5):
                print("Hệ số phong độ chỉ được nằm trong khoảng 0.5 đến 2.5.")
                continue
            break
        except ValueError:
            print("Hệ số phong độ phải là số thực. Vui lòng nhập lại.")

    players[idx]["form_multiplier"] = new_form
    print(f"\nThành công: Đã cập nhật hệ số phong độ cho {p_name}.")
    print(f"Hệ số mới: x{new_form}")
    logging.info(f"Updated form multiplier for {players[idx]['player_id']} to {new_form}")

def calculate_match_points(players: list) -> None:
    """Tính toán điểm thưởng tích lũy cho fan sở hữu token sau trận đấu."""
    print("\n--- CHẤM ĐIỂM SAU TRẬN ĐẤU ---")
    pid = input("Nhập mã tuyển thủ: ")
    idx = find_player_by_id(players, pid)

    if idx is None:
        print("Không tìm thấy tuyển thủ!")
        return

    p_name = players[idx].get("name", "Unknown")
    multiplier = players[idx].get("form_multiplier", 1.0)

    while True:
        try:
            base_points_input = input("Nhập điểm gốc của trận đấu: ").strip()
            base_points = int(base_points_input)
            if base_points < 0:
                print("Điểm gốc không thể âm.")
                continue
            break
        except ValueError:
            print("Điểm gốc của trận đấu phải là số nguyên.")

    # Thuật toán tính điểm tích lũy: Điểm thực nhận = Điểm gốc * Hệ số phong độ
    calculated_points = base_points * multiplier
    players[idx]["match_points"] = players[idx].get("match_points", 0) + calculated_points

    print(f"\n>> Tuyển thủ {p_name} nhận được {int(calculated_points)} điểm (Hệ số x{multiplier}).")
    print(f"Tổng điểm: {int(players[idx]['match_points'])}")
    logging.info(f"Added {calculated_points} match points to {players[idx]['player_id']}")

def main():
    while True:
        print("\n===== HỆ THỐNG RIKKEI ESPORTS FANTASY =====")
        print("1. Xem Sàn Giao Dịch Tuyển Thủ")
        print("2. Đầu tư Fan Token")
        print("3. Rút vốn (Hoàn trả Token)")
        print("4. Biến động phong độ (Cập nhật hệ số)")
        print("5. Chấm điểm sau trận đấu")
        print("6. Thoát hệ thống")
        print("==================================================")
        
        choice = input("Chọn chức năng (1-6): ").strip()
        if choice == "1":
            display_market(players_data)
        elif choice == "2":
            invest_tokens(players_data)
        elif choice == "3":
            withdraw_tokens(players_data)
        elif choice == "4":
            update_form(players_data)
        elif choice == "5":
            calculate_match_points(players_data)
        elif choice == "6":
            print("\nĐóng hệ thống Rikkei Esports Fantasy.")
            logging.info("System closed and exited safely.")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng nhập từ 1 đến 6.")
            logging.warning("Invalid menu choice selected.")

if __name__ == "__main__":
    main()