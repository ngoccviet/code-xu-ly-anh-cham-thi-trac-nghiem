import sys 
import cv2 
import numpy as np         
import function1 
from PyQt5 import QtCore, QtGui, QtWidgets 
from batdau import Ui_SecondWindow  # Tệp .py được chuyển đổi từ Qt Designer (ui) 
from trangchu import Ui_MainWindow 
from chinhsua_ui import MaDeThiApp, ma_de_thi 
import serial 
import time 
class MainHandle(QtWidgets.QMainWindow, Ui_SecondWindow): 
    def __init__(self): 
        super().__init__()  # Gọi constructor của QMainWindow 
        self.setupUi(self)  # Thiết lập giao diện từ tệp UI 
        # Biến khởi tạo 
        self.trang_chu_ui = Ui_MainWindow() 
        self.abat_dau_ui = Ui_SecondWindow() 
        # Khởi tạo giao diện trang chủ 
        self.trang_chu_ui.setupUi(self) 
        self.trang_chu_ui.bat_dau.clicked.connect(self.mo_abatdau) 
        #tạo giao diện chỉnh sửa mã đề thi  
        self.ma_de_app = MaDeThiApp() 
    def mo_abatdau(self): 
        # Chuyển sang giao diện AbatDau 
        self.abat_dau_ui.setupUi(self) 
        self.abat_dau_ui.Back_trang_chu.clicked.connect(self.mo_trangchu) 
        self.cap = None  # Biến lưu camera 
        self.timer = QtCore.QTimer(self)  # Timer để cập nhật khung hình liên tục 
        # Các QLabel để hiển thị thông tin số báo danh , mã đề thi và điểm   
        self.number_sbd = None  # thiết lập ô số báo danh ban đầu 
        self.number_mdt = None  # thiết lập ô mã đề thi ban đầu 
        self.tong_diem = None   # thiết lập ô điểm ban đầu  
        self.widthimg = 1050    # chọn mặc định kích thước chiều rộng, chiều dài cho ảnh     
        self.heightimg = 740      
        self.do_dai1 = 150       
        self.do_dai2 = 50 
        self.excel_file=None 
        # khi nhấn nút kết nối Mở Camera với hàm start_camera 
        self.abat_dau_ui.mo_cam.clicked.connect(self.start_camera) 
        #khi nhấn nút kết nối Chụp ảnh với hàm chup_lai_anh 
        self.abat_dau_ui.chup_anh.clicked.connect(self.chup_lai_anh) 
        #khi nhấn nút kết nối Chấm điểm và hiển thị với hàm cham_diem_va_hien _thi 
        self.abat_dau_ui.cham_hien_thi.clicked.connect(self.cham_diem_va_hien_thi) 
        #khi nhấn nút kết nối lưu excel với hàm luu_excel 
        self.abat_dau_ui.luu_excel.clicked.connect(self.luu_file_excel) 
        self.abat_dau_ui.mo_excel.clicked.connect(self.mo_file_excel) 
        self.abat_dau_ui.chinh_sua.clicked.connect(self.chinh_sua_ma_de) 
    def mo_file_excel(self): 
        file_path = function1.open_file() 
        function1.open_selected_file(file_path) 
    def luu_file_excel(self): 
        excel_file = function1.get_save_path("bai1.xlsx") 
        self.excel_file = excel_file 
    def mo_trangchu(self): 
        # Quay lại giao diện Trang Chủ 
        self.trang_chu_ui.setupUi(self) 
        self.trang_chu_ui.bat_dau.clicked.connect(self.mo_abatdau) 
        arduino1 = serial.Serial('COM8', 9600, timeout=1) 
        # Gửi lệnh CLEAR để xóa LCD 
        arduino1.write(b"CLEAR\n") 
        arduino1.close() 
    def chinh_sua_ma_de(self): 
        self.ma_de_app.show() 
        print(ma_de_thi) 
    def start_camera(self): 
        self.abat_dau_ui.hien_thi_sbd.clear() 
        self.abat_dau_ui.hien_thi_diem.clear() 
        self.abat_dau_ui.hien_thi_mdt.clear() 
        #hàm đây để mở hoặc tắt camera  
        if self.cap is None:  # Nếu chưa mở camera 
            self.cap = cv2.VideoCapture(1)  # Mở camera (chọn bằng 1 để mở cam bằng elgato camera ) 
            if not self.cap.isOpened():  # điều kiện để kiểm tra xem camera có hoạt động không 
                QtWidgets.QMessageBox.critical(self, "Lỗi", "Không thể mở camera. Vui lòng kiểm tra thiết bị!") 
                self.cap = None 
                return 
            # Bắt đầu cập nhật khung hình 
            self.timer.timeout.connect(self.update_frame) 
            self.timer.start(30)  # Cập nhật khung hình trên khung_camera mỗi 30ms 
            #và chuyển đổi chữ 'Mở camera' thành 'Tắt camera'  
            self.abat_dau_ui.mo_cam.setText("Tắt Camera") 
            arduino = serial.Serial('COM8', 9600, timeout=1) 
            arduino.write(b"CLEAR\n") 
            arduino.close() 
        else:  # Nếu camera đã mở, tắt camera 
            self.timer.stop()  # Dừng Timer 
            self.cap.release()  # Giải phóng camera 
            self.cap = None 
            self.abat_dau_ui.khung_camera.clear()  # Xóa hình ảnh trên QLabel 
            self.abat_dau_ui.khung_cat.clear()  # Xóa hình ảnh trên QLabel 
            self.abat_dau_ui.mo_cam.setText("Mở Camera") 
    #hàm cập nhập khung hình trên camera 
    def update_frame(self): 
        if self.cap is not None: 
            ret, frame = self.cap.read() 
            if ret: 
                anh_da_cat = frame.copy() 
                heightframe, widthframe, _ = frame.shape 
                # Tọa độ và kích thước các hình chữ nhật ở 4 góc của camera đưa vào mảng rectanglas theo thứ tự  
                # góc trên trái, góc trên phải , góc dưới trái và góc dưới phải 
                rectangles = [ 
                    (0, 0, self.do_dai1, self.do_dai2), 
                    (widthframe - self.do_dai1, 0, self.do_dai1, self.do_dai2), 
                    (0, heightframe - self.do_dai2, self.do_dai1, self.do_dai2), 
                    (widthframe - self.do_dai1, heightframe - self.do_dai2, self.do_dai1, 
self.do_dai2), 
                ] 

 
                # hiển thị 4 ô chữ nhật đó lên camera  
                crops = [] 
                for x, y, w, h in rectangles: 
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2) 
                    crops.append(anh_da_cat[y:y + h, x:x + w]) 
                # cắt từng ô chữ nhật ra để xử lý ,tìm và xác định tâm của hình vuông có trong ô chữ nhật  
                contours_data = [function1.tien_xu_ly_anh(crop) for crop in crops] 
                toa_do_tams = [ 
                    function1.tim_hinh_vuong_o_goc(contours, anh_da_cat, x, y) 
                    for contours, (x, y, w, h) in zip(contours_data, rectangles) 
                ] 
                #sau khi xác định được tâm 4 hình vuông => cắt ảnh theo 4 tọa độ ta được ảnh cần để mang đi xử lý chấm điểm  
                warped_image = None 
                if None in toa_do_tams: 
                    cv2.putText(frame, "Hay Dat Anh Vao Dung Vi Tri!", (400, 400), 
cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2) 
                else: 
                    pts1 = np.float32(toa_do_tams) 
                    pts2 = np.float32([[0,0],[self.widthimg,0], [0,self.heightimg], 
[self.widthimg, self.heightimg]]) 
                    matrix = cv2.getPerspectiveTransform(pts1, pts2) 
                    warped_image = cv2.warpPerspective(anh_da_cat, matrix, 
(self.widthimg, self.heightimg)) 
                self.warped_image = warped_image 
                # Hiển thị frame trên QLabel khung_camera 
                self.display_image(frame, self.abat_dau_ui.khung_camera) 
                # Hiển thị ảnh đã cắt warped_image trên QLabel khung_cat 
                if warped_image is not None: 
                    self.display_cut_image(warped_image, self.abat_dau_ui.khung_cat) 
                else: 
                    self.abat_dau_ui.khung_cat.clear() 
    def display_image(self, image, label): 
        #Chuyển đổi ảnh OpenCV (BGR) thành QPixmap và hiển thị lên QLabel. 
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB) 
        height, width, channel = image.shape 
        bytes_per_line = 3 * width 
        qimg=QtGui.QImage(image.data,width,height,bytes_per_line, 
        QtGui.QImage.Format_RGB888) 
        label.setPixmap(QtGui.QPixmap.fromImage(qimg)) 
    def display_cut_image(self, image, label): 
        if image is None:  # Kiểm tra nếu ảnh rỗng 
            QtWidgets.QMessageBox.warning(self, "Cảnh báo", "Không có ảnh để hiển thị.") 
            return 
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)  # Chuyển từ BGR sang RGB 
        height, width, channel = image.shape 
        bytes_per_line = 3 * width 
        qimg = QtGui.QImage(image.data, width, height, bytes_per_line, 
        QtGui.QImage.Format_RGB888) 
        # Chuyển QImage thành QPixmap 
        pixmap = QtGui.QPixmap.fromImage(qimg) 
        # Điều chỉnh kích thước để nằm gọn trong QLabel khung_cat 
        label_width = label.width() 
        label_height = label.height() 
        scaled_pixmap=pixmap.scaled(label_width,label_height, 
        QtCore.Qt.KeepAspectRatio) 
        x_offset = (label_width - scaled_pixmap.width()) // 2 
        # Tạo QPixmap nền trống có kích thước của QLabel 
        background = QtGui.QPixmap(label_width, label_height) 
        background.fill(QtCore.Qt.white)  # Màu nền trắng (hoặc có thể thay đổi màu  nền) 
        # Vẽ ảnh đã chỉnh kích thước vào nền, căn giữa theo chiều ngang 
        painter = QtGui.QPainter(background) 
        painter.setRenderHint(QtGui.QPainter.Antialiasing) 
        painter.drawPixmap(x_offset, 0, scaled_pixmap)  # Căn giữa ảnh theo chiều ngang 
        painter.end() 
        # Hiển thị ảnh đã căn giữa lên QLabel (khung_camera) 
        label.setPixmap(background) 
        # # Hiển thị trên QLabel 
        # label.setPixmap(scaled_pixmap) 
    def chup_lai_anh(self): 
    #khi nhấn nút chụp ảnh => lưu ảnh đã xử lý vào file khi đã nhấn nút  
        if self.warped_image is not None:  # Kiểm tra nếu ảnh đã được cắt 
            self.timer.stop()  # Dừng Timer 
            self.cap.release()  # Giải phóng camera 
            self.cap = None 
            self.abat_dau_ui.mo_cam.setText("Mở Camera") # thiết lập lại chữ trong nút thành Mở camera 
            self.abat_dau_ui.khung_camera.clear()  # Xóa hình ảnh trên QLabel khung_camera 
            #self.khung_cat.clear() 
            self.display_cut_image(self.warped_image, self.abat_dau_ui.khung_camera) 
            cv2.imwrite("anh_test.png", self.warped_image)  # Lưu ảnh vào file 
            QtWidgets.QMessageBox.information(self, "Thông báo", "Ảnh đã được lưu thành công!") 
        else: 
            QtWidgets.QMessageBox.warning(self, "Cảnh báo", "Không có ảnh để lưu.") 
    def closeEvent(self, event): 
        #trước khi đóng ứng dụng cần phải giải phóng tài nguyên  
        if self.cap is not None: 
            self.timer.stop()  # Dừng Timer 
            self.cap.release()  # Giải phóng camera 
        super().closeEvent(event)  # Gọi hàm closeEvent của lớp cha 
    def cham_diem_va_hien_thi(self): 
        if self.warped_image is None: 
            QtWidgets.QMessageBox.warning(self, "Cảnh báo", "Không có ảnh để thực hiện chấm điểm.") 
        else: 
            widthimg = 1050 
            heightimg = 740 
            img = cv2.imread('anh_test.png') 
            img = cv2.resize(img,(widthimg, heightimg)) 
            imgcham4diemlenphieu=img.copy() 
            imgcrop_trac_nghiem=img.copy() 
            imgphieudacat=img.copy() 
            imgfinal=img.copy() 
            cnts = function1.tien_xu_ly_anh(imgphieudacat) 
            rectcon1 = function1.rectcoutours(cnts)  
            crop_o_trac_nghiem=rectcon1[2] 
            cv2.drawContours(imgphieudacat, crop_o_trac_nghiem, -1, (0, 255, 0), 3) 
            #cv2.imshow("anhhhhhhhhhhhhhhhhhhhh",imgphieudacat) 
            #cv2.waitKey(0) 
            diemcrop_trac_nghiem= function1.cham_4_diem_len_khung(rectcon1[0]) 
            diemcrop_so_bao_danh=function1.cham_4_diem_len_khung(rectcon1[2]) 
            diemcrop_ma_de_thi=function1.cham_4_diem_len_khung(rectcon1[4]) 
            ans_blocks=[] 
            if diemcrop_trac_nghiem.size !=0 and diemcrop_so_bao_danh.size !=0 and diemcrop_ma_de_thi.size !=0: 
                        #xử lý cắt các câu trắc nghiệm từ 1- 10 
                cv2.drawContours(imgcham4diemlenphieu, diemcrop_trac_nghiem, -1, (255, 0, 0), 5) 
                diemcrop_trac_nghiem_1= function1.xap_sep_lai(diemcrop_trac_nghiem) 
                ptsa1=np.float32(diemcrop_trac_nghiem_1) 
                ptsa2=np.float32([[0,0], [400, 0], [0,800], [400, 800]]) 
                matrix1= cv2.getPerspectiveTransform(ptsa1, ptsa2) 
                imgcrop_1_10= cv2.warpPerspective(imgcrop_trac_nghiem, matrix1,(400,800) ) 
                    #xử lý cắt số báo danh  
                cv2.drawContours(imgcham4diemlenphieu, diemcrop_so_bao_danh, -1, (255, 0, 0), 5) 
                diemcrop_so_bao_danh1= function1.xap_sep_lai(diemcrop_so_bao_danh) 
                ptsb1=np.float32(diemcrop_so_bao_danh1) 
                ptsb2=np.float32([[0,0], [200, 0], [0,400], [200, 400]]) 
                matrix2= cv2.getPerspectiveTransform(ptsb1, ptsb2) 
                imgcrop_so_bao_danh= cv2.warpPerspective(imgcrop_trac_nghiem, matrix2,(200,400)) 
                #xử lý cắt mã đề thi  
                cv2.drawContours(imgcham4diemlenphieu, diemcrop_ma_de_thi, -1, (255, 0, 0), 5) 
                diemcrop_ma_de_thi1= function1.xap_sep_lai(diemcrop_ma_de_thi) 
                ptsc1=np.float32(diemcrop_ma_de_thi1) 
                ptsc2=np.float32([[0,0], [70, 0], [0,350], [70, 350]]) 
                matrix3= cv2.getPerspectiveTransform(ptsc1, ptsc2)  
                imgcrop_ma_de_thi= cv2.warpPerspective(imgcrop_trac_nghiem, matrix3,(70,350)) 
                anh_cat_so_bao_danh=imgcrop_so_bao_danh.copy() 
                anh_cat_ma_de_thi=imgcrop_ma_de_thi.copy() 
                anh_da_cat_1_10= imgcrop_1_10.copy() 
                tong_o_sbd=10 
                lua_chon_sbd=6 
                tong_o_mdt=10 
                lua_chon_mdt=3 
                anh_hien_thi_o_khoanh_sbd,myindex_sbd=function1.xu_ly_anh_o_mdt_va_sbd(anh_cat_so_bao_danh, lua_chon_sbd, tong_o_sbd, ptsb2, ptsb1, widthimg,heightimg) 
                anh_hien_thi_o_khoanh_mdt, myindex_mdt=function1.xu_ly_anh_o_mdt_va_sbd(anh_cat_ma_de_thi, lua_chon_mdt, tong_o_mdt, ptsc2, ptsc1, widthimg,heightimg) 
                # chuyển đổi ảnh xám sau đó nhị phân ngược ảnh 2 hộp trắc nghiệm  
                img_hien_thi_sbd_len_khung_chinh=cv2.addWeighted(imgfinal, 0.6,anh_hien_thi_o_khoanh_sbd, 1.7, 0) 
                img_hien_thi_mdt_len_khung_chinh=cv2.addWeighted(imgfinal, 0.6,anh_hien_thi_o_khoanh_mdt, 1.7, 0) 
                print(myindex_sbd) 
                print(myindex_mdt) 
                number_sbd, dem_sbd=function1.xu_ly_o_khi_co_mang_sbd_mdt(myindex_sbd) 
                if number_sbd !=None: 
                    print(f"Số Báo Danh lấy {len(myindex_sbd)-dem_sbd} chữ số ") 
                    print(number_sbd) 
                    self.number_sbd=number_sbd 
                    number_lcd_sbd=number_sbd 
                else: 
                    number_sbd ="Khoanh lỗi" 
                    number_lcd_sbd="LOI" 
                    print("Số báo danh bị khoanh lỗi") 
                    self.number_sbd="Số báo danh lỗi " 
                number_mdt, dem_mdt=function1.xu_ly_o_khi_co_mang_sbd_mdt(myindex_mdt)        
                if number_mdt !=None: 
                    print(f"Mã đề thi lấy {len(myindex_mdt)-dem_mdt} chữ số ") 
                    print(number_mdt) 
                    self.number_mdt=number_mdt 
                    number_lcd_mdt= number_mdt 
                else: 
                    number_mdt="khoanh Lỗi" 
                    number_lcd_mdt="LOI" 
                    print("Mã đê thi bị khoanh lỗi") 
                    self.number_mdt="Mã đề thi lỗi" 
 
                if number_mdt not in ma_de_thi: 
                    print("Mã đề không tồn tại!") 
                    tong_diem=0 
                    self.number_mdt=f"{number_mdt} , Mã đề không tồn tại" 
                    number_lcd_mdt="SAI" 
                    img_hien_thi_hoan_chinh =cv2.bitwise_or(img_hien_thi_sbd_len_khung_chinh, img_hien_thi_mdt_len_khung_chinh) 
                else: 
                    dap_an = ma_de_thi[number_mdt]  # Lấy đáp án của mã đề 
                    print(f"Đáp án của mã đề {number_mdt}: {dap_an}") 
                    img_hien_thi_ans_nen_den_1, diem_hop_1=function1.xu_ly_tung_o_va_hien_thi_len_anh(anh_da_cat_1_10, ptsa1, ptsa2,dap_an, widthimg, heightimg) 
                    img_hien_thi_ans_len_khung_chinh=cv2.addWeighted(imgfinal, 0.6,img_hien_thi_ans_nen_den_1, 1.7, 0) 
                    img_hien_thi_sbd_len_khung_chinh=cv2.addWeighted(imgfinal, 0.6,anh_hien_thi_o_khoanh_sbd, 1.7, 0) 
                    img_hien_thi_mdt_len_khung_chinh=cv2.addWeighted(imgfinal, 0.6,anh_hien_thi_o_khoanh_mdt, 1.7, 0) 
           
                    img_hien_thi_ans_sbd=cv2.bitwise_or(img_hien_thi_ans_len_khung_chinh, img_hien_thi_sbd_len_khung_chinh) 
                    img_hien_thi_hoan_chinh=cv2.bitwise_or(img_hien_thi_ans_sbd, img_hien_thi_mdt_len_khung_chinh) 
                    tong_diem = diem_hop_1 
                    print("tong diem: ", tong_diem) 
                #TẠO FILES EXCEL 
                # excel_file = "ket_qua_trac_nghiem.xlsx" 
 
                # function1.create_excel_file(excel_file) 
                # function1.update_excel(excel_file, number_sbd, number_mdt, tong_diem) 
                # Mở cổng serial (COM port của Arduino) 
                self.tong_diem=tong_diem 
                ser = serial.Serial('COM8', 9600)  #  
                time.sleep(2) 
                # Dữ liệu cần gửi (số báo danh, mã đề thi và điểm) 
                sbd = number_lcd_sbd 
                mdt = number_lcd_mdt 
                diem = tong_diem 
                # Chuyển các dữ liệu thành chuỗi và gửi qua cổng serial 
                ser.write(f"{sbd},{mdt},{diem}\n".encode())  # Dữ liệu cách nhau bằng dấu ',' 
                # Đóng cổng serial 
                ser.close() 
                if self.excel_file:  # Kiểm tra nếu người dùng chọn đường dẫn 
                    # Tạo file Excel nếu chưa tồn tại 
                    function1.create_excel_file(self.excel_file) 
                    # Ví dụ chấm bài và cập nhật kết quả 
                    function1.update_excel(self.excel_file, number_sbd, number_mdt, tong_diem)   
                else: 
                    default_excel_file = "default_bai1.xlsx" 
                    function1.create_excel_file(default_excel_file) 
                    # Ví dụ chấm bài và cập nhật kết quả 
                    function1.update_excel(default_excel_file, number_sbd, number_mdt, tong_diem) 
 
                self.display_cut_image(img_hien_thi_hoan_chinh, self.abat_dau_ui.khung_camera) 
                self.cap_nhap() 
    def cap_nhap(self): 
        self.abat_dau_ui.hien_thi_sbd.setText( str(self.number_sbd)) 
        self.abat_dau_ui.hien_thi_sbd.setStyleSheet("font: 14pt; color: blue;")  # Đặt kiểu chữ và màu sắc 
        # Cập nhật mã đề thi lên QLabel 
        self.abat_dau_ui.hien_thi_mdt.setText( str(self.number_mdt)) 
        self.abat_dau_ui.hien_thi_mdt.setStyleSheet("font: 14pt; color: green;") # Cập nhật điểm lên QLabel 
        self.abat_dau_ui.hien_thi_diem.setText(str(self.tong_diem)) 
        self.abat_dau_ui.hien_thi_diem.setStyleSheet("font: 14pt; color: red;") 
    if __name__ == "__main__": 
        app = QtWidgets.QApplication(sys.argv) 
        MainWindow = MainHandle()  # Tạo đối tượng cửa sổ chính 
        MainWindow.show()  # Hiển thị giao diện 
        sys.exit(app.exec_())  # Vòng lặp sự kiện