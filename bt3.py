# 1. point_value_vnd được đặt làm Class Attribute vì đây là quy định chung áp dụng đồng bộ
#    cho toàn bộ hệ thống thẻ thành viên của quán. Nếu đưa vào __init__ (Instance Attribute),
#    mỗi thẻ sẽ giữ một bản sao tỷ giá riêng. Khi thực hiện Chức năng 5, ta sẽ phải lặp qua 
#    từng thẻ đã tồn tại để sửa đổi thủ công, vừa gây lãng phí bộ nhớ vừa dễ dẫn đến tình trạng 
#    bất đồng bộ dữ liệu (thẻ mới cập nhật, thẻ cũ chưa cập nhật).

# 2. is_valid_card_id nên dùng @staticmethod vì đây là một hàm logic tiện ích (utility function)
#    chỉ nhận vào một chuỗi thuần túy để kiểm tra định dạng, không hề truy cập hay phụ thuộc vào
#    trạng thái của Class hay Instance nào. Hoàn toàn KHÔNG bắt buộc phải tạo object trước mới 
#    kiểm tra được, nhờ @staticmethod ta có thể gọi trực tiếp thông qua tên lớp MemberCard.is_valid_card_id().

# 3. Tính đóng gói bằng Name Mangling (__points) đã ẩn thuộc tính này khỏi sự can thiệp trực tiếp
#    từ bên ngoài (ví dụ: card.points = 1000). Điều này giải quyết triệt để bài toán bảo mật gian lận 
#    điểm số từ phía nhân viên hoặc lỗi hệ thống gán nhầm dữ liệu, bắt buộc mọi hành vi thay đổi điểm 
#    phải đi qua luồng nghiệp vụ chuẩn hóa là earn_points() và redeem_points().

class MemberCard:
    point_value_vnd = 1000

    def __init__(self, card_id, name):
        self.card_id = card_id
        self.name = name
        self.__points = 0
        self.__tier = "Standard"

    @property
    def points(self):
        return self.__points

    @property
    def tier(self):
        return self.__tier

    @staticmethod
    def is_valid_card_id(card_id):
        if len(card_id) != 4:
            return False
        if not card_id.startswith("RC"):
            return False
        if not card_id[2:].isdigit():
            return False
        return True

    @classmethod
    def update_point_value(cls, new_value):
        cls.point_value_vnd = new_value

    def earn_points(self, bill_amount):
        points_earned = int(bill_amount // 10000)
        self.__points += points_earned
        print(f"\nKhách hàng: {self.name}")
        print(f"Hóa đơn: {bill_amount:,} VNĐ")
        print(f"Số điểm được tích: {points_earned}")
        print(f"Tổng điểm hiện tại: {self.__points}")
        
        if self.__points >= 100 and self.__tier != "VIP":
            self.__tier = "VIP"
            print("\nChúc mừng! Khách hàng đã được nâng hạng lên VIP.")
        
        print(f"Hạng thẻ hiện tại: {self.__tier}")

    def redeem_points(self, points_to_use):
        if points_to_use <= 0:
            print("\nSố điểm sử dụng phải lớn hơn 0.")
            return
        
        if points_to_use > self.__points:
            print("\nKhông thể đổi điểm!")
            print("Số điểm muốn sử dụng vượt quá số điểm hiện có.")
            print(f"Điểm hiện tại của khách: {self.__points}")
            print("Điểm cũ được giữ nguyên:")
            print(f"Số điểm sau giao dịch: {self.__points}")
            return

        self.__points -= points_to_use
        discount = points_to_use * MemberCard.point_value_vnd
        print(f"\nĐã trừ {points_to_use} điểm.")
        print(f"Khách hàng được giảm giá {discount:,} VNĐ vào hóa đơn!")
        print(f"Số điểm còn lại: {self.__points}")
        print(f"Hạng thẻ hiện tại: {self.__tier}")


def find_card(cards_database, card_id):
    for card in cards_database:
        if card.card_id == card_id:
            return card
    return None


def main():
    cards_database = []

    while True:
        print("\n===== HỆ THỐNG THẺ THÀNH VIÊN RIKKEI COFFEE =====")
        print("1. Xem danh sách thẻ thành viên")
        print("2. Đăng ký thẻ mới")
        print("3. Khách mua hàng (Tích điểm)")
        print("4. Khách dùng điểm (Đổi ưu đãi)")
        print("5. Cập nhật tỷ giá quy đổi điểm (Hệ thống)")
        print("6. Thoát chương trình")
        print("======================================================")
        
        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            print("\n--- DANH SÁCH THẺ THÀNH VIÊN ---")
            if not cards_database:
                print("Chưa có thẻ thành viên nào trong hệ thống.")
                continue
            for idx, card in enumerate(cards_database, 1):
                print(f"{idx}. Mã: {card.card_id} | Tên: {card.name:<15} | Điểm: {card.points:<3} | Hạng: {card.tier}")

        elif choice == "2":
            print("\n--- ĐĂNG KÝ THẺ THÀNH VIÊN MỚI ---")
            card_id = input("Nhập mã thẻ: ").strip()
            
            if not MemberCard.is_valid_card_id(card_id):
                print("Mã thẻ không hợp lệ! Định dạng chuẩn phải là RCxx (Ví dụ: RC01).")
                continue
                
            if find_card(cards_database, card_id) is not None:
                print("\nMã thẻ đã tồn tại trong hệ thống!")
                print("Vui lòng kiểm tra lại.")
                continue

            name = input("Nhập tên khách hàng: ").strip().title()
            new_card = MemberCard(card_id, name)
            cards_database.append(new_card)
            
            print("\nĐăng ký thẻ thành viên thành công!")
            print(f"Mã thẻ: {new_card.card_id}")
            print(f"Tên khách hàng: {new_card.name}")
            print(f"Điểm ban đầu: {new_card.points}")
            print(f"Hạng thẻ: {new_card.tier}")

        elif choice == "3":
            print("\n--- KHÁCH MUA HÀNG - TÍCH ĐIỂM ---")
            card_id = input("Nhập mã thẻ: ").strip()
            card = find_card(cards_database, card_id)
            
            if card is None:
                print("Mã thẻ không tồn tại trong hệ thống.")
                continue

            try:
                bill_amount = float(input("Nhập tổng tiền hóa đơn: ").strip())
                if bill_amount < 0:
                    print("Số tiền hóa đơn không hợp lệ.")
                    continue
                card.earn_points(bill_amount)
            except ValueError:
                print("Vui lòng nhập số tiền hợp lệ.")

        elif choice == "4":
            print("\n--- KHÁCH DÙNG ĐIỂM - ĐỔI ƯU ĐÃI ---")
            print(f"Tỷ giá hiện tại là: 1 điểm = {MemberCard.point_value_vnd:,} VNĐ")
            card_id = input("Nhập mã thẻ: ").strip()
            card = find_card(cards_database, card_id)
            
            if card is None:
                print("Mã thẻ không tồn tại trong hệ thống.")
                continue

            try:
                points_to_use = int(input("Nhập số điểm muốn sử dụng: ").strip())
                card.redeem_points(points_to_use)
            except ValueError:
                print("Vui lòng nhập số nguyên hợp lệ.")

        elif choice == "5":
            print("\n--- CẬP NHẬT TỶ GIÁ QUY ĐỔI ĐIỂM ---")
            print(f"Tỷ giá hiện tại: 1 điểm = {MemberCard.point_value_vnd:,} VNĐ")
            try:
                new_value = int(input("Nhập tỷ giá mới cho 1 điểm: ").strip())
                if new_value <= 0:
                    print("Tỷ giá phải lớn hơn 0.")
                    continue
                MemberCard.update_point_value(new_value)
                print("\nCập nhật tỷ giá thành công!")
                print(f"Tỷ giá mới: 1 điểm = {MemberCard.point_value_vnd:,} VNĐ")
            except ValueError:
                print("Vui lòng nhập số nguyên hợp lệ.")

        elif choice == "6":
            print("\nCảm ơn bạn đã sử dụng hệ thống thẻ thành viên Rikkei Coffee!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng nhập từ 1 đến 6.")


if __name__ == "__main__":
    main()