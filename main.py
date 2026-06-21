from abc import ABC, abstractmethod

# ==========================================
# 1. CLASS DEFINITIONS & BUSINESS LOGIC
# ==========================================

class BaseProduct(ABC):
    """
    Abstract Base Class định nghĩa bộ khung chuẩn cho mọi loại hàng hóa trong kho.
    Không thể khởi tạo trực tiếp đối tượng từ lớp này.
    """
    # Class Attributes (Thuộc tính cấp lớp)
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000  # Phí lưu kho cơ bản/ngày (VND)

    def __init__(self, product_code: str, product_name: str):
        self.product_code = product_code
        # Sử dụng setter để chuẩn hóa tên ngay khi khởi tạo
        self.product_name = product_name 
        # Private Attribute: Đóng gói số lượng tồn kho bảo mật
        self.__stock_quantity = 0.0

    @property
    def product_name(self) -> str:
        return self._product_name

    @product_name.setter
    def product_name(self, value: str):
        # Tự động chuẩn hóa Tên sản phẩm: In hoa, xóa khoảng trắng thừa ở 2 đầu
        self._product_name = " ".join(value.strip().split()).upper()

    @property
    def stock_quantity(self) -> float:
        """Property đọc số lượng tồn kho hiện tại, không có setter trực tiếp."""
        return self.__stock_quantity

    # Trợ phương thức nội bộ để thay đổi giá trị biến private trong các lớp con
    def _update_stock_quantity(self, value: float):
        self.__stock_quantity = value

    @abstractmethod
    def import_stock(self, quantity: float):
        """Phương thức trừu tượng bắt buộc các lớp con định nghĩa quy trình nhập kho."""
        pass

    @abstractmethod
    def export_stock(self, quantity: float):
        """Phương thức trừu tượng bắt buộc các lớp con định nghĩa quy trình xuất kho."""
        pass

    def __add__(self, other):
        """
        Operator Overloading: Nạp chồng toán tử cộng (+).
        Bẫy số 3: Kiểm tra kiểu dữ liệu đối ứng có kế thừa từ BaseProduct không.
        """
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return int(self.stock_quantity + other.stock_quantity)

    def __lt__(self, other):
        """
        Operator Overloading: Nạp chồng toán tử so sánh nhỏ hơn (<).
        Bẫy số 3: Kiểm tra kiểu dữ liệu đối ứng.
        """
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity < other.stock_quantity

    @staticmethod
    def validate_product_code(product_code: str) -> bool:
        """Static Method: Kiểm tra mã sản phẩm phải bắt đầu bằng chữ và dài đúng 10 ký tự."""
        if len(product_code) == 10 and product_code[0].isalpha():
            return True
        return False

    @classmethod
    def update_warehouse_name(cls, new_name: str):
        """Class Method: Cho phép cập nhật tên chuỗi kho hàng trên toàn hệ thống."""
        cls.warehouse_name = new_name


class ColdStorageProduct(BaseProduct):
    """Subclass 1: Phục vụ quản lý hàng đông lạnh cần kiểm soát nhiệt độ."""
    
    def __init__(self, product_code: str, product_name: str, required_temperature: float):
        # Sử dụng super().__init__() để kế thừa từ lớp cha BaseProduct
        super().__init__(product_code, product_name)
        self.required_temperature = required_temperature

    def import_stock(self, quantity: float):
        """Ghi đè phương thức: Nhập kho bình thường."""
        if quantity <= 0:
            print("[Lỗi] Số lượng nhập phải lớn hơn 0.")
            return False
        new_qty = self.stock_quantity + quantity
        self._update_stock_quantity(new_qty)
        return True

    def export_stock(self, quantity: float) -> tuple:
        """
        Ghi đè phương thức: Xuất kho đông lạnh chịu thêm 5% phí hao hụt bảo quản.
        Trả về (success_status, loss_qty, total_deducted)
        """
        if quantity <= 0:
            print("[Lỗi] Số lượng xuất phải lớn hơn 0.")
            return False, 0, 0
        
        loss_qty = quantity * 0.05
        total_deducted = quantity + loss_qty
        
        if self.stock_quantity < total_deducted:
            print(f"[Lỗi] Không đủ hàng trong kho. Cần tổng {total_deducted} đơn vị (gồm 5% hao hụt).")
            return False, 0, 0
            
        new_qty = self.stock_quantity - total_deducted
        self._update_stock_quantity(new_qty)
        return True, loss_qty, total_deducted

    def apply_cooling_cost(self) -> float:
        """Instance Method: Tính toán chi phí vận hành máy lạnh phát sinh dựa trên lượng tồn kho."""
        # Giả định công thức: số lượng tồn * giá nền * hệ số nhiệt độ âm
        cooling_cost = self.stock_quantity * 150 * abs(self.required_temperature)
        return cooling_cost


class HazardousProduct(BaseProduct):
    """Subclass 2: Quản lý hóa chất/chất dễ cháy có giới hạn an toàn nghiêm ngặt."""
    
    def __init__(self, product_code: str, product_name: str, max_safety_limit: float = 500.0):
        super().__init__(product_code, product_name)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity: float):
        """
        Ghi đè phương thức: Bẫy số 2 - Kiểm tra logic an toàn nghiêm ngặt trước khi nhập.
        """
        if quantity <= 0:
            print("[Lỗi] Số lượng nhập phải lớn hơn 0.")
            return False
        if self.stock_quantity + quantity > self.max_safety_limit:
            # Từ chối nhập kho nếu vượt ngưỡng an toàn của phân khu
            return False
        
        new_qty = self.stock_quantity + quantity
        self._update_stock_quantity(new_qty)
        return True

    def export_stock(self, quantity: float):
        """Ghi đè phương thức: Xuất kho bình thường theo quy trình an toàn."""
        if quantity <= 0:
            print("[Lỗi] Số lượng xuất phải lớn hơn 0.")
            return False
        if self.stock_quantity < quantity:
            print("[Lỗi] Số lượng tồn kho không đủ để xuất.")
            return False
            
        new_qty = self.stock_quantity - quantity
        self._update_stock_quantity(new_qty)
        return True


class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    """
    Multiple Inheritance Subclass: Kế thừa từ cả ColdStorageProduct và HazardousProduct.
    Tuân thủ nghiêm ngặt MRO để giải quyết xung đột phương thức.
    """
    def __init__(self, product_code: str, product_name: str, required_temperature: float, max_safety_limit: float = 500.0):
        # Khởi tạo đa kế thừa tường minh bằng cách gọi trực tiếp hàm dựng theo chuỗi MRO
        ColdStorageProduct.__init__(self, product_code, product_name, required_temperature)
        HazardousProduct.__init__(self, product_code, product_name, max_safety_limit)

    def import_stock(self, quantity: float):
        """Tích hợp cơ chế chặn giới hạn an toàn nghiêm ngặt từ HazardousProduct trước khi nhập."""
        if self.stock_quantity + quantity > self.max_safety_limit:
            return False
        # Nếu an toàn, tiếp tục chuyển tiếp quy trình nhập kho cho nhánh ColdStorageProduct
        return ColdStorageProduct.import_stock(self, quantity)

    def export_stock(self, quantity: float):
        """Tích hợp cơ chế chịu hao hụt 5% từ nhánh ColdStorageProduct khi xuất kho."""
        return ColdStorageProduct.export_stock(self, quantity)


# ==========================================
# 2. THIRD-PARTY CARRIERS (DUCK TYPING)
# ==========================================

class FedExCarrier:
    def ship_package(self, product: BaseProduct, quantity: float):
        print(f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        return True

class DHLCarrier:
    def ship_package(self, product: BaseProduct, quantity: float):
        print(f"[Hệ thống DHL Logistics]: Đang đóng gói container chuyên dụng cho {product.product_name}...")
        return True

# Hàm toàn cục độc lập áp dụng Duck Typing kỹ thuật
def dispatch_to_carrier(carrier_agent, product: BaseProduct, quantity: float):
    """
    Bẫy số 4: Không kiểm tra kiểu dữ liệu của đối tác vận chuyển, chỉ gọi hàm.
    Nếu đối tượng không có phương thức ship_package, Python sẽ ném AttributeError.
    """
    try:
        # Thử thách tính năng của Duck Typing
        success = carrier_agent.ship_package(product, quantity)
        if success:
            print("Xác thực đối tác bằng Duck Typing thành công!")
            # Trừ bớt lượng hàng hóa sau khi bàn giao cho bên vận chuyển thành công
            # Đối với hàng Hybrid/Cold thì việc xuất kho tại đây sẽ tự kích hoạt luật hao hụt
            return True
    except AttributeError:
        print("[Lỗi Nguy Hiểm] Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật!")
        return False


# ==========================================
# 3. CLI INTERFACE MENU SYSTEM
# ==========================================

def main():
    products = []
    current_product = None

    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
        print("1. Đăng ký mã hàng hóa mới (Chọn loại sản phẩm)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nhập / Xuất kho (Đa hình)")
        print("4. Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội")
        print("5. Kiểm tra tính năng gộp lô hàng & So sánh tồn kho (Overloading)")
        print("6. Điều phối vận chuyển qua Đối tác thứ ba (Duck Typing)")
        print("7. Thoát chương trình")
        print("==========================================")
        
        # In nhanh trạng thái thực thể đang được chọn để người dùng dễ theo dõi
        if current_product:
            print(f"-> [SẢN PHẨM ACTIVE]: {current_product.product_name} ({current_product.product_code}) | Tồn: {current_product.stock_quantity}")
        else:
            print("-> [SẢN PHẨM ACTIVE]: Chưa chọn sản phẩm nào.")
            
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("\n--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
            print("1. Cold Storage Product (Hàng Đông Lạnh)")
            print("2. Hazardous Product (Hàng Nguy Hiểm)")
            print("3. Hybrid Premium Product (Hàng Lai Cao Cấp)")
            print("4. [THỬ NGHIỆM BẪY ĐỘC] Khởi tạo trực tiếp Abstract Class BaseProduct")
            
            type_choice = input("Chọn loại sản phẩm (1-4): ").strip()
            
            if type_choice == "4":
                # Bẫy số 1: Thử nghiệm khởi tạo trực tiếp Abstract Class
                print("[HỆ THỐNG]: Đang thử nghiệm ép khởi tạo trực tiếp BaseProduct...")
                try:
                    failed_product = BaseProduct("AMZXXXXXXX", "FAKE PRODUCT")
                except TypeError as e:
                    print(f"-> Đánh bẫy thành công! Hệ thống ngăn chặn lỗi: {e}")
                continue

            if type_choice not in ["1", "2", "3"]:
                print("[Lỗi] Lựa chọn không hợp lệ.")
                continue

            code = input("Nhập mã sản phẩm 10 ký tự: ").strip()
            # Sử dụng staticmethod để thẩm định dữ liệu đầu vào
            if not BaseProduct.validate_product_code(code):
                print("Mã sản phẩm không hợp lệ! Phải bắt đầu bằng chữ và gồm đúng 10 ký tự.")
                continue

            name = input("Nhập tên sản phẩm: ")

            if type_choice == "1":
                try:
                    temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                    new_prod = ColdStorageProduct(code, name, temp)
                    print(f"Đăng ký sản phẩm Đông Lạnh thành công! Tên chuẩn hóa: {new_prod.product_name}")
                except ValueError:
                    print("[Lỗi] Nhiệt độ nhập vào phải là một số thực.")
                    continue
            elif type_choice == "2":
                try:
                    limit = float(input("Nhập hạn mức an toàn lưu trữ tối đa (đơn vị): "))
                    new_prod = HazardousProduct(code, name, limit)
                    print(f"Đăng ký sản phẩm Nguy Hiểm thành công! Tên chuẩn hóa: {new_prod.product_name}")
                except ValueError:
                    print("[Lỗi] Hạn mức phải là một số thực.")
                    continue
            elif type_choice == "3":
                try:
                    temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                    limit = float(input("Nhập hạn mức an toàn lưu trữ tối đa (đơn vị): "))
                    new_prod = HybridPremiumProduct(code, name, temp, limit)
                    print(f"Đăng ký sản phẩm Lai Cao Cấp thành công! Tên chuẩn hóa: {new_prod.product_name}")
                except ValueError:
                    print("[Lỗi] Định dạng dữ liệu số nhập vào sai sót.")
                    continue

            products.append(new_prod)
            current_product = new_prod

        elif choice == "2":
            if not current_product:
                print("[Lỗi] Chưa chọn hoặc chưa tạo sản phẩm nào trong hệ thống!")
                continue
            
            print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
            print(f"Loại sản phẩm: {current_product.__class__.__name__}")
            print(f"Chuỗi kho: {current_product.warehouse_name}")
            print(f"Mã sản phẩm: {current_product.product_code}")
            print(f"Tên sản phẩm: {current_product.product_name}")
            print(f"Số lượng tồn kho: {current_product.stock_quantity} đơn vị")
            
            if hasattr(current_product, 'required_temperature'):
                print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
            if hasattr(current_product, 'max_safety_limit'):
                print(f"Hạn mức an toàn tối đa: {current_product.max_safety_limit} đơn vị")
                
            print("\n[KIỂM TRA KỸ THUẬT] Thứ tự kế thừa phương thức (MRO) của lớp này:")
            for idx, cls in enumerate(current_product.__class__.__mro__, 1):
                print(f"  {idx}. {cls}")

        elif choice == "3":
            if not current_product:
                print("[Lỗi] Bạn phải chọn hoặc khởi tạo một sản phẩm trước.")
                continue

            print("\n--- GIAO DỊCH NHẬP / XUẤT KHO (ĐA HÌNH) ---")
            print("1. Nhập kho")
            print("2. Xuất kho")
            tx_choice = input("Chọn giao dịch (1-2): ").strip()

            try:
                qty = float(input("Nhập số lượng hàng hóa giao dịch: "))
            except ValueError:
                print("[Lỗi] Số lượng phải là số.")
                continue

            if tx_choice == "1":
                # Tính đa hình tự động rẽ nhánh hành vi xử lý dựa trên loại đối tượng active
                success = current_product.import_stock(qty)
                if success:
                    print(f"Nhập kho thành công! Tồn kho mới: {current_product.stock_quantity}")
                else:
                    print(f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép.")
            elif tx_choice == "2":
                # Kiểm tra xem sản phẩm có hành vi hao hụt đặc thù (Cold/Hybrid) không bằng cách check kiểu trả về
                res = current_product.export_stock(qty)
                if isinstance(res, tuple):
                    success, loss, total = res
                    if success:
                        print("Xuất kho thành công!")
                        print(f" Số lượng yêu cầu: {qty} đơn vị")
                        print(f" Số lượng hao hụt bảo quản (5%): {loss} đơn vị")
                        print(f" Tổng số lượng khấu trừ trong kho: {total} đơn vị")
                else:
                    if res: # Đối với hàng Hazardous thông thường trả về True/False
                        print(f"Xuất kho thành công! Tồn kho còn lại: {current_product.stock_quantity}")
            else:
                print("[Lỗi] Lựa chọn sai.")

        elif choice == "4":
            if not current_product:
                print("[Lỗi] Chưa cấu hình sản phẩm.")
                continue
            
            print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
            # Kiểm tra xem sản phẩm hiện tại có tính chất đông lạnh hay không
            if isinstance(current_product, ColdStorageProduct):
                cost = current_product.apply_cooling_cost()
                print(f"Số lượng tồn kho hiện tại: {current_product.stock_quantity} đơn vị")
                print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
                print(f"Chi phí làm lạnh phát sinh trong ngày: +{cost:,.0f} VND")
            else:
                print(f"[Từ chối] Tính năng không hỗ trợ cho dòng sản phẩm thông thường ({current_product.__class__.__name__}).")

        elif choice == "5":
            if not current_product:
                print("[Lỗi] Bạn cần tạo sản phẩm hiện tại trước.")
                continue
            if len(products) < 2:
                print("[Yêu cầu] Hệ thống phải có ít nhất 2 sản phẩm trở lên để thực hiện so sánh đối ứng.")
                continue

            print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHO (OPERATOR OVERLOADING) ---")
            print(f"Sản phẩm hiện tại (A): {current_product.product_name} (Tồn kho: {current_product.stock_quantity} đơn vị)")
            print("Danh sách các sản phẩm khác đang có trong kho:")
            
            other_products = [p for p in products if p != current_product]
            for i, p in enumerate(other_products, 1):
                print(f"  {i}. Mã: {p.product_code} | Tên: {p.product_name} (Tồn: {p.stock_quantity})")
            
            try:
                idx_choice = int(input(f"Chọn sản phẩm đối ứng (B) từ 1 đến {len(other_products)}: ")) - 1
                target_product = other_products[idx_choice]
            except (ValueError, IndexError):
                print("[Lỗi] Chọn sai mục.")
                continue

            # Thực hiện nạp chồng toán tử so sánh __lt__
            is_less = current_product < target_product
            if is_less:
                print(f"[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A ÍT HƠN tồn kho sản phẩm B.")
            else:
                print(f"[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A LỚN HƠN HOẶC BẰNG tồn kho sản phẩm B.")

            # Thực hiện nạp chồng toán tử cộng __add__
            total_qty = current_product + target_product
            print(f"[Kết quả Tổng hợp (__add__)]: Tổng số lượng tồn kho của cả 2 mã sản phẩm là: {total_qty} đơn vị.")

            # Thử nghiệm Bẫy số 3: Cộng sản phẩm với một kiểu dữ liệu lạ (String)
            print("\n[HỆ THỐNG THỬ NGHIỆM BẪY SỐ 3]: Thử cộng sản phẩm với một chuỗi ký tự 'Amazon'...")
            try:
                broken_add = current_product + "Amazon"
            except TypeError:
                print("-> Đánh bẫy thành công! Hệ thống trả về NotImplemented, Python tự kích hoạt TypeError hợp lý.")

        elif choice == "6":
            if not current_product:
                print("[Lỗi] Chưa chọn sản phẩm để điều phối.")
                continue

            print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
            print("1. Vận chuyển qua đối tác FedEx")
            print("2. Vận chuyển qua đối tác DHL")
            print("3. [THỬ NGHIỆM BẪY ĐỘC] Giao hàng cho đối tác lừa đảo (Không có hàm ship_package)")
            
            carrier_choice = input("Chọn đối tác vận chuyển (1-3): ").strip()
            
            if carrier_choice == "1":
                agent = FedExCarrier()
            elif carrier_choice == "2":
                agent = DHLCarrier()
            elif carrier_choice == "3":
                # Tạo một class rỗng không ký kết hợp đồng kỹ thuật để test lỗi AttributeError
                class FraudulentCarrier: pass 
                agent = FraudulentCarrier()
            else:
                print("[Lỗi] Lựa chọn sai.")
                continue

            try:
                ship_qty = float(input("Nhập số lượng hàng hóa bàn giao: "))
            except ValueError:
                print("[Lỗi] Số lượng không hợp lệ.")
                continue

            # Gọi hàm toàn cục sử dụng cơ chế Duck Typing để giao dịch
            if carrier_choice in ["1", "2"]:
                # Nếu đối tác chuẩn, thực hiện quy trình xuất kho trước khi bàn giao
                # Tận dụng tính đa hình của hàm xuất kho để tự động xử lý hao hụt
                res = current_product.export_stock(ship_qty)
                success_status = res[0] if isinstance(res, tuple) else res
                
                if success_status:
                    dispatch_to_carrier(agent, current_product, ship_qty)
            else:
                # Đối với bẫy số 4: Ép chạy trực tiếp để kiểm thử lỗi hệ thống bắt ngoại lệ độc lập
                dispatch_to_carrier(agent, current_product, ship_qty)

        elif choice == "7":
            print("\nCảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
            break
        else:
            print("[Lỗi] Vui lòng nhập số từ 1 đến 7 tương ứng với các menu.")

if __name__ == "__main__":
    main()