import sys 
import json 
import os 
from PyQt5.QtWidgets import ( QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QListWidget, QMessageBox ) 
# Đường dẫn tới tệp JSON 
FILE_PATH = "ma_de_thi.json" 
# Hàm tải dữ liệu từ tệp JSON 
def load_data(): 
    if os.path.exists(FILE_PATH): 
        with open(FILE_PATH, "r") as file: 
            return json.load(file)  # Đọc dữ liệu từ tệp JSON 
    return {}  # Trả về dữ liệu rỗng nếu tệp không tồn tại 
# Hàm lưu dữ liệu vào tệp JSON 
def save_data(data): 
    with open(FILE_PATH, "w") as file: 
        json.dump(data, file, indent=4)  # Ghi dữ liệu vào tệp JSON 
# Danh sách các mã đề và đáp án, tải từ tệp JSON 
ma_de_thi = load_data() 
class MaDeThiApp(QMainWindow): 
    def __init__(self): 
        super().__init__() 
        self.setWindowTitle("Quản lý Mã đề thi và Đáp án") 
        self.setGeometry(100, 100, 600, 400) 
        # Widget chính 
        self.main_widget = QWidget() 
        self.setCentralWidget(self.main_widget) 

        # Layout chính 
        self.layout = QVBoxLayout() 
        # Nhập mã đề 
        self.ma_de_label = QLabel("Mã đề:") 
        self.ma_de_input = QLineEdit() 
        self.layout.addWidget(self.ma_de_label) 
        self.layout.addWidget(self.ma_de_input) 
        # Nhập đáp án 
        self.dap_an_label = QLabel("Đáp án (cách nhau bởi dấu phẩy):") 
        self.dap_an_input = QLineEdit() 
        self.layout.addWidget(self.dap_an_label) 
        self.layout.addWidget(self.dap_an_input) 
        # Nút chức năng 
        self.button_layout = QHBoxLayout() 
        self.tra_cuu_button = QPushButton("Tra cứu đáp án") 
        self.them_sua_button = QPushButton("Thêm/Sửa mã đề") 
        self.xoa_button = QPushButton("Xóa mã đề") 
        self.button_layout.addWidget(self.tra_cuu_button) 
        self.button_layout.addWidget(self.them_sua_button) 
        self.button_layout.addWidget(self.xoa_button) 
        self.layout.addLayout(self.button_layout) 
        # Kết quả và danh sách mã đề 
        self.result_label = QLabel("Kết quả:") 
        self.layout.addWidget(self.result_label) 
        self.danh_sach_label = QLabel("Danh sách mã đề:") 
        self.layout.addWidget(self.danh_sach_label) 
        self.danh_sach_list = QListWidget() 
        self.layout.addWidget(self.danh_sach_list) 
        self.main_widget.setLayout(self.layout) 
        # Cập nhật danh sách ban đầu 
        self.update_danh_sach() 
        # Kết nối sự kiện 
        self.tra_cuu_button.clicked.connect(self.tra_cuu_dap_an) 
        self.them_sua_button.clicked.connect(self.them_sua_ma_de) 
        self.xoa_button.clicked.connect(self.xoa_ma_de) 
    def update_danh_sach(self): 
        """Cập nhật danh sách mã đề trên giao diện.""" 
        self.danh_sach_list.clear() 
        for ma_de, dap_an in ma_de_thi.items(): 
            dap_an_str = ", ".join(map(str, dap_an))  # Chuyển đáp án thành chuỗi 
            self.danh_sach_list.addItem(f"{ma_de}: {dap_an_str}") 

 
    def tra_cuu_dap_an(self): 
        """Tra cứu đáp án của một mã đề.""" 
        ma_de = self.ma_de_input.text() 
        if ma_de in ma_de_thi: 
            dap_an = ma_de_thi[ma_de] 
            self.result_label.setText(f"Đáp án: {', '.join(map(str, dap_an))}") 
        else: 
            self.result_label.setText("Mã đề không tồn tại!") 
    def them_sua_ma_de(self): 
        """Thêm hoặc sửa mã đề thi.""" 
        ma_de = self.ma_de_input.text() 
        dap_an = self.dap_an_input.text().split(",") 
        if not ma_de: 
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập mã đề!") 
            return 
        if len(dap_an) != 10: 
            QMessageBox.warning(self, "Lỗi", "Đáp án phải có đúng 10 câu!") 
            return 
        try: 
            # Chuyển đáp án sang dạng số nguyên 
            dap_an = [int(x.strip()) for x in dap_an] 
        except ValueError: 
            QMessageBox.warning(self, "Lỗi", "Đáp án phải là các số nguyên!") 
            return 
        ma_de_thi[ma_de] = dap_an 
        save_data(ma_de_thi)  # Lưu dữ liệu sau khi cập nhật 
        QMessageBox.information(self, "Thành công", f"Đã cập nhật mã đề {ma_de}.") 
        self.update_danh_sach() 
    def xoa_ma_de(self): 
        """Xóa một mã đề.""" 
        ma_de = self.ma_de_input.text() 
        if ma_de in ma_de_thi: 
            del ma_de_thi[ma_de] 
            save_data(ma_de_thi)  # Lưu dữ liệu sau khi xóa 
            QMessageBox.information(self, "Thành công", f"Đã xóa mã đề {ma_de}.") 
            self.update_danh_sach() 
        else: 
            QMessageBox.warning(self, "Lỗi", "Mã đề không tồn tại!") 