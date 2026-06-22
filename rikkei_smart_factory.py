import abc
import logging

logging.basicConfig(
    filename="iot_system.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
class BaseDevice(abc.ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000
    def __init__(self, device_code, device_name):
        if not BaseDevice.validate_device_code(device_code):
            raise ValueError("[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.")
        self._device_code = device_code
        self._device_name = device_name.strip().upper()
        self.__operating_hours = 0
    @property
    def operating_hours(self):
        return self.__operating_hours
    def add_hours(self, hours):
        if not isinstance(hours, (int, float)) or hours <= 0:
            raise ValueError("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")
        self.__operating_hours += hours
    @staticmethod
    def validate_device_code(device_code):
        return len(device_code) == 10 and device_code[0].isalpha()
    @classmethod
    def update_maintenance_cost(cls, new_cost):
        cls.base_maintenance_cost = new_cost
    @abc.abstractmethod
    def track_performance(self):
        pass
    @abc.abstractmethod
    def run_diagnostic(self):
        pass
    def __add__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
        return self.operating_hours + other.operating_hours
    def __lt__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
        return self.operating_hours < other.operating_hours
class ProductionRobot(BaseDevice):
    def __init__(self, device_code, device_name):
        super().__init__(device_code, device_name)
        self.completed_products = 0
    def add_products(self, products):
        if not isinstance(products, int) or products < 0:
            raise ValueError("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")
        self.completed_products += products
    def track_performance(self):
        try:
            oee = (self.completed_products / (self.operating_hours * 1000)) * 100 if self.operating_hours > 0 else 0
            return f"Chỉ số hiệu suất thiết bị tổng thể (OEE): {oee:.1f}%"
        except Exception as e:
            logging.error(str(e))
            return "[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai!"
    def run_diagnostic(self):
        if self.completed_products > 10000:
            return f"[Cảnh báo]: Robot đã vượt ngưỡng sản lượng! ({self.completed_products} sản phẩm)"
        return f"Robot hoạt động ổn định. Chi phí bảo trì: {self.base_maintenance_cost} VND"
class ThermalSensor(BaseDevice):
    def __init__(self, device_code, device_name):
        super().__init__(device_code, device_name)
        self.current_temperature = 25.0
        self.safety_threshold = 80.0
    def update_temperature(self, temp):
        if not isinstance(temp, (int, float)):
            raise ValueError("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")
        self.current_temperature = temp
    def track_performance(self):
        return f"Biên độ nhiệt hiện tại: {self.current_temperature}°C"
    def run_diagnostic(self):
        if self.current_temperature > self.safety_threshold:
            return f"[Cảnh báo hệ thống]: Nguy hiểm: Vượt ngưỡng nhiệt! (Nhiệt độ hiện tại: {self.current_temperature}°C / Ngưỡng an toàn: {self.safety_threshold}°C)"
        return f"Cảm biến hoạt động ổn định. Chi phí bảo trì: {self.base_maintenance_cost} VND"
class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_code, device_name):
        ProductionRobot.__init__(self, device_code, device_name)
        ThermalSensor.__init__(self, device_code, device_name)
def export_telemetry_data(data_gateway, device_object):
    try:
        data_gateway.process_stream(device_object)
    except AttributeError:
        raise AttributeError("[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.")
class MQTTEngineGateway:
    def process_stream(self, device_object):
        print("[Hệ thống MQTT Engine]: Xuất dữ liệu thành công cho thiết bị", device_object._device_code)
class ERPReportGateway:
    def process_stream(self, device_object):
        print("[Hệ thống ERP]: Đồng bộ dữ liệu thành công cho thiết bị", device_object._device_code)

def main():
    devices_list = []
    current_device = None

    while True:
        try:
            print("*" * 60)
            print("\n--- HỆ THỐNG QUẢN LÝ THIẾT BỊ IOT ---")
            print("1. Đăng ký & Khởi tạo thiết bị IoT mới")
            print("2. Xem thông tin thiết bị & MRO")
            print("3. Check-in giờ vận hành & Cập nhật hiệu suất")
            print("4. Thực thi quy trình tự chẩn đoán kỹ thuật")
            print("5. Cộng gộp thời gian & So sánh hao mòn")
            print("6. Xuất dữ liệu vận hành ra Cổng ngoại vi")
            print("7. Thoát chương trình")
            print("*" * 60)

            choice = input("Chọn chức năng (1-7): ").strip()
            if choice == "1":
                print("--- ĐĂNG KÝ THIẾT BỊ IOT MỚI ---")
                print("1. Production Robot")
                print("2. Thermal Sensor")
                print("3. Hybrid Smart Actuator")
                type_choice = input("Chọn phân loại thiết bị (1-3): ").strip()
                code = input("Nhập mã thiết bị 10 ký tự: ").strip()
                name = input("Nhập tên thiết bị: ").strip()

                try:
                    if type_choice == "1":
                        current_device = ProductionRobot(code, name)
                    elif type_choice == "2":
                        current_device = ThermalSensor(code, name)
                    elif type_choice == "3":
                        current_device = HybridSmartActuator(code, name)
                    else:
                        print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ!")
                        continue
                    devices_list.append(current_device)
                    print(f"[Thành công]: Đăng ký {current_device.__class__.__name__} thành công!")
                except Exception as e:
                    print(str(e))
            elif choice == "2":
                if not current_device:
                    print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
                else:
                    print("--- THÔNG TIN THIẾT BỊ HIỆN TẠI ---")
                    print("Loại thiết bị:", current_device.__class__.__name__)
                    print("Nhà máy:", current_device.factory_name)
                    print("Mã thiết bị:", current_device._device_code)
                    print("Tên thiết bị:", current_device._device_name)
                    print("Số giờ vận hành:", current_device.operating_hours)
                    if isinstance(current_device, ProductionRobot):
                        print("Sản phẩm hoàn thành:", current_device.completed_products)
                    if isinstance(current_device, ThermalSensor):
                        print("Nhiệt độ hiện tại:", current_device.current_temperature)
                    print("[Hệ thống MRO]:", " -> ".join(cls.__name__ for cls in current_device.__class__.mro()))
            elif choice == "3":
                if not current_device:
                    print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối!")
                else:
                    try:
                        hours = float(input("Nhập số giờ chạy mới phát sinh: "))
                        current_device.add_hours(hours)
                        if isinstance(current_device, ProductionRobot):
                            products = int(input("Nhập số lượng sản phẩm hoàn thành mới bổ sung: "))
                            current_device.add_products(products)
                        print("[Thành công]: Đã cập nhật số liệu vận hành.")
                        print("Tổng số giờ chạy tích lũy:", current_device.operating_hours)
                        print(current_device.track_performance())
                    except Exception as e:
                        print(str(e))
            elif choice == "4":
                if not current_device:
                    print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối!")
                else:
                    print("--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
                    print(current_device.run_diagnostic())
                    print("Định mức chi phí bảo trì hệ thống dự kiến:", f"{BaseDevice.base_maintenance_cost:,} VND")
            elif choice == "5":
                if not current_device or len(devices_list) < 2:
                    print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Cần ít nhất 2 thiết bị để so sánh.")
                else:
                    print("--- KIỂM KÊ & SO SÁNH TẢI (OPERATOR OVERLOADING) ---")
                    print(f"Thiết bị hiện tại (A): {current_device._device_code} (Số giờ chạy: {current_device.operating_hours} giờ)")
                    for d in devices_list:
                        if d != current_device:
                            print(f"- {d._device_code} ({d._device_name} - {d.operating_hours} giờ)")
                    code_b = input("Chọn mã thiết bị đối ứng (B): ").strip()
                    device_b = next((d for d in devices_list if d._device_code == code_b), None)
                    if not device_b:
                        print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ!")
                    else:
                        try:
                            if current_device < device_b:
                                print("[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A ÍT HƠN thiết bị B.")
                            else:
                                print("[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A NHIỀU HƠN hoặc BẰNG thiết bị B.")
                            total_hours = current_device + device_b
                            print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời gian tải vận hành của cả 2 thiết bị là: {total_hours} giờ.")
                        except Exception as e:
                            print(str(e))
            elif choice == "6":
                if not current_device:
                    print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối!")
                else:
                    print("--- XUẤT DỮ LIỆU VẬN HÀNH RA CỔNG NGOẠI VI ---")
                    print("1. Xuất dữ liệu qua cổng MQTT (Cloud Stream)")
                    print("2. Đồng bộ số liệu vào hệ thống quản trị ERP")
                    gateway_choice = input("Chọn cổng kết nối ngoại vi (1-2): ").strip()
                    try:
                        if gateway_choice == "1":
                            export_telemetry_data(MQTTEngineGateway(), current_device)
                        elif gateway_choice == "2":
                            export_telemetry_data(ERPReportGateway(), current_device)
                        else:
                            print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ!")
                    except Exception as e:
                        print(str(e))
            elif choice == "7":
                print("Cảm ơn bạn đã sử dụng hệ thống Quản lý Thiết bị Rikkei Smart Factory IoT Pro!")
                break
            else:
                print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
        except Exception as e:
            print(str(e))

if __name__ == "__main__":
    main()
