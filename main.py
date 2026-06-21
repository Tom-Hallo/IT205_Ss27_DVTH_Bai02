from abc import ABC, abstractmethod

class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, product_name):
        self.product_code = product_code
        self.product_name = product_name.strip().upper()
        self._BaseProduct__stock_quantity = 0

    @property
    def stock_quantity(self):
        return self._BaseProduct__stock_quantity

    def _set_stock(self, quantity):
        self._BaseProduct__stock_quantity = quantity

    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity + other.stock_quantity

    def __lt__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity < other.stock_quantity

    @staticmethod
    def validate_product_code(product_code):
        return len(product_code) == 10 and product_code[0].isalpha()

    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name


class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, product_name, required_temperature):
        super().__init__(product_code, product_name)
        self.required_temperature = required_temperature

    def import_stock(self, quantity):
        self._set_stock(self.stock_quantity + quantity)

    def export_stock(self, quantity):
        loss = quantity * 0.05
        self._set_stock(self.stock_quantity - (quantity + loss))

    def apply_cooling_cost(self):
        return self.stock_quantity * 3000


class HazardousProduct(BaseProduct):
    def __init__(self, product_code, product_name, max_safety_limit):
        super().__init__(product_code, product_name)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError("Safety limit exceeded")
        self._set_stock(self.stock_quantity + quantity)

    def export_stock(self, quantity):
        self._set_stock(self.stock_quantity - quantity)


class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(self, product_code, product_name, required_temperature, max_safety_limit):
        ColdStorageProduct.__init__(self, product_code, product_name, required_temperature)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError("Safety limit exceeded")
        self._set_stock(self.stock_quantity + quantity)


class FedExCarrier:
    def ship_package(self, product, quantity):
        product.export_stock(quantity)


class DHLCarrier:
    def ship_package(self, product, quantity):
        product.export_stock(quantity)


def dispatch_to_carrier(carrier_agent, product, quantity):
    try:
        carrier_agent.ship_package(product, quantity)
    except AttributeError:
        print("Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật")


if __name__ == "__main__":
    print("Amazon Inventory Simulator Pro")