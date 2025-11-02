import os 
import cv2  
import numpy as np 
import openpyxl 
from openpyxl import Workbook 
from openpyxl.styles import Font 
from tkinter import Tk, filedialog 
def tim_hinh_vuong_o_goc(contours, img, x, y): 
    rectcon =[] 
    for cnt in contours: 
        area= cv2.contourArea(cnt)  
        if(area>50): 
            epsilon = 0.04 * cv2.arcLength(cnt, True) 
            approx = cv2.approxPolyDP(cnt, epsilon, True) 
        if len(approx) == 4:  # Kiểm tra nếu contour có 4 cạnh 
            rectcon.append(cnt) 
        #rectcon=sorted(rectcon,key=lambdac:(-cv2.contourArea(c), cv2.boundingRect(c)[0])) 
    rectcon = sorted(rectcon, key=cv2.contourArea, reverse=True) 
    #cv2.drawContours(img, rectcon[0], -1, (0,255,0), 2) 
    #cv2.imshow("aaaaaaaaaaaaaa", img ) 
    if not rectcon : 
    #print("khong tìm thấy ô vuông ở góc") 
        return None 
    else : 
        M = cv2.moments(rectcon[0]) 
        if M["m00"] != 0: 
            cX = int(M["m10"] / M["m00"]) 
            cY = int(M["m01"] / M["m00"]) 
            toa_do_tam = (cX, cY) 
            #print(toa_do_tam) 
        if toa_do_tam is not None: 
            toa_do_tam_anh_goc = (toa_do_tam[0] + x, toa_do_tam[1] + y) 
            #print("Tọa độ tâm của hình vuông trong ảnh gốc là:", toa_do_tam_anh_goc) 
        return toa_do_tam_anh_goc 
def tien_xu_ly_anh(img): 
    if len(img.shape) == 2: 
        imggray = img  # Ảnh đã là grayscale, không cần chuyển đổi 
    elif len(img.shape) == 3 and img.shape[2] == 3: 
    # Chuyển đổi sang grayscale nếu ảnh là BGR 
        imggray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) 
    #imggray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) 
    #edges_kirsch = kirsch_operator(imggray) 
     
    imgblur = cv2.GaussianBlur(imggray,(5,5),0) 
    #_, thresholded = cv2.threshold(imgblur, 220, 255, cv2.THRESH_BINARY) 
    imgcanny=cv2.Canny(imgblur, 100, 200 ) 
    #k=np.ones((3,3), np.uint8) 
    #imgcanny = cv2.dilate(imgcanny, k, iterations=3) 
    contours,_=cv2.findContours(imgcanny,cv2.RETR_EXTERNAL, 
cv2.CHAIN_APPROX_NONE) 
    #cv2.drawContours(img, contours, -1, (0,255,0), 1) 
    #cv2.imshow("anhcanny", imgcanny) 
    #cv2.waitKey(0) 
    return contours 
def rectcoutours(coutous): 
    rectcon=[] 
    for i in coutous: 
        area= cv2.contourArea(i) 
        #print(area) 
        if area >500: 
            peri= cv2.arcLength(i, True) 
            approx= cv2.approxPolyDP(i, 0.02*peri, True) 
            #print("haha", len(approx)) 
            if len(approx)==4: 
                rectcon.append(i) 
    #rectcon= sorted(rectcon, key=cv2.contourArea, reverse=True) 
    #rectcon = sorted(rectcon, key=lambda c: (cv2.boundingRect(c)[0], cv2.contourArea(c))) 

 
    rectcon = sorted(rectcon, key=lambda c: (-cv2.contourArea(c), cv2.boundingRect(c)[0])) 
    return rectcon 
def cham_4_diem_len_khung(cont): 
    peri= cv2.arcLength(cont, True) 
    approx= cv2.approxPolyDP(cont, 0.02*peri, True) 
    return approx 
def xap_sep_lai(mypoints): 
    mypoints= mypoints.reshape((4,2)) 
    mypointsnew=np.zeros((4,2),np.float32) 
    add = mypoints.sum(1) 
    #print(mypoints) 
    #print(add) 
    mypointsnew[0]=mypoints[np.argmin(add)]#[0, 0] 
    mypointsnew[3]=mypoints[np.argmax(add)]#[w, h] 
    diff = np.diff(mypoints, axis=1) 
    mypointsnew[1]=mypoints[np.argmin(diff)]# [w , 0] 
    mypointsnew[2]=mypoints[np.argmax(diff)]#[0,w] 
    #print(diff) 
    return mypointsnew 
def cat_o_dap_an(img): 
    rows= np.vsplit(img, 10) 
    #cv2.imshow("aaa", rows[22]) 
    boxes=[] 
    padding_tren =-7 
    padding_duoi=-8 
    padding_trai=-7 
    padding_phai=-7 
    for r in rows: 
        cols= np.hsplit(r,5) 
        for box in range(1,5): 
            # Tính kích thước của ô 
            box_height = cols[box].shape[0] 
            box_width = cols[box].shape[1] 
            # Tính toán các giới hạn cắt với padding 
            top = max(0, 0 - padding_tren)  # Padding ở trên 
            bottom = min(box_height, box_height + padding_duoi)  # Padding ở dưới 
            left = max(0, 0 - padding_trai)  # Padding bên trái 
            right = min(box_width, box_width + padding_phai)  # Padding bên phải 
            # Cắt ô với padding 
            padded_box = cols[box][top:bottom, left:right]  
            boxes.append(padded_box) 
            #boxes.append(cols[box]) 
            #cv2.imshow("aaa", cols[box]) 
    return boxes 
def hien_thi_cau_tra_loi(img , myindex, diem_so , dap_an, tong_cau_hoi_hop_1, Lua_chon, danh_sach_dap_an_tren_1, danh_sach): 
    total_columns = 6  # Tổng số cột  
    used_columns = total_columns - 1 #bỏ đi 1 cột đầu tiên là số thứ tự các câu trả lời  
    sec_w= int(img.shape[1]/used_columns)# chiều rộng của mỗi cột  
    sec_h= int (img.shape[0]/tong_cau_hoi_hop_1) #chiều cao của mỗi hàng  
    dem = 0 
    for x in range(0, tong_cau_hoi_hop_1): 
        myans = myindex[x]  # danh sách đáp án đã tô 
        if myans == -1:  
            ans = danh_sach[dem] 
            for i in range(ans): 
                element = danh_sach_dap_an_tren_1[dem][i] 
                cx_e = ((element+1) *sec_w) + sec_w//2 
                cy_e =(x*sec_h) + sec_h//2 
                if element == 0:  # Nếu cột là cột thứ 1 (tính từ 0) 
                    cx_e += 4  # thêm xê dịch vào tọa độ x 
                elif element == 1: 
                    cx_e +=5 
                elif element == 2:  # Nếu cột là cột thứ 3 (tính từ 0) 
                    cx_e += 4  # Thêm xê dịch vào tọa độ x 
                elif element == 3:  # Nếu cột là cột thứ 4 (tính từ 0) 
                    cx_e += 0  # Thêm xê dịch vào tọa độ x 
                cv2.circle(img, (cx_e,cy_e), 18, (0, 0, 255),cv2.FILLED) 
            dem=dem+1 
        cx = ((myans+1)*sec_w) + sec_w//2 
        cy =(x*sec_h) + sec_h//2 
        if myans == 0:  # Nếu cột là cột thứ 1 (tính từ 0) 
            cx += 4  # thêm xê dịch vào tọa độ x 
        elif myans == 1: 
            cx += 5 
        elif myans == 2:  # Nếu cột là cột thứ 3 (tính từ 0) 
            cx += 4  # Thêm xê dịch vào tọa độ x 
        elif myans == 3:  # Nếu cột là cột thứ 4 (tính từ 0) 
            cx += 0  # Thêm xê dịch vào tọa độ x 
        if diem_so[x] == 1: 
            cv2.circle(img, (cx,cy), 18, (0,255,0),cv2.FILLED) 

 
        else: 
            if(myans!=-1): 
                cv2.circle(img, (cx,cy), 18,(0,0,255),cv2.FILLED) 
            correctans = dap_an[x] 
            cx1 = ((correctans+1) *sec_w) + sec_w//2 
            cy1 =(x*sec_h) + sec_h//2 
            if correctans == 0:  # Nếu cột là cột thứ 1(tính từ 0) 
                cx1 += 4  # Thêm xê dịch vào tọa độ x 
            elif correctans == 1: 
                cx1 +=5 
            elif correctans == 2:  # Nếu cột là cột thứ 3 (tính từ 0) 
                cx1 += 4  # Thêm xê dịch vào tọa độ x 
            elif correctans == 3:  # Nếu cột là cột thứ 4 (tính từ 0) 
                cx1 += 0  # Thêm xê dịch vào tọa độ x 
            cv2.circle(img, (cx1,cy1), 10, (0,128,128),cv2.FILLED) 
    return img  
def xu_ly_tung_o_va_hien_thi_len_anh(anh_da_cat,ptsx1,ptsx2, 
dap_an_cua_tung_o, widthimg,heightimg ): 
    tong_cau_hoi_1_hop=10 
    lua_chon= 4 
    # chuyển đổi ảnh xám sau đó nhị phân ngược ảnh 2 hộp trắc nghiệm  
    if len(anh_da_cat.shape) == 2: 
        imggray_1_25 = anh_da_cat  # Ảnh đã là grayscale, không cần chuyển đổi 
    elif len(anh_da_cat.shape) == 3 and anh_da_cat.shape[2] == 3: 
    # Chuyển đổi sang grayscale nếu ảnh là BGR 
        imggray_1_25 = cv2.cvtColor(anh_da_cat, cv2.COLOR_BGR2GRAY) 
    #imggray_1_25 = cv2.cvtColor(anh_da_cat,cv2.COLOR_BGR2GRAY) # CONVERT TO GRAYSCALE 
    imgThresh_1_25=cv2.threshold(imggray_1_25,135, 
255,cv2.THRESH_BINARY_INV )[1] # APPLY THRESHOLD AND INVERSE 
    #cv2.imshow("anhrproviopgh", imgThresh_1_25) 
    #cv2.waitKey(0) 
    #print(imgThresh_1_25) 
    hop_dap_an_1_25=cat_o_dap_an(imgThresh_1_25) 
    #cv2.imshow("anhnnnnnn", hop_dap_an_1_25[3]) 
    #cv2.waitKey(0) 
    #chỉ ra các lựa chọn trong hộp thứ nhất  
    mypixelval = np.zeros((tong_cau_hoi_1_hop,lua_chon)) 
    count_c=0 
    count_r=0 
    for image in hop_dap_an_1_25: 

        #cv2.imshow(str(countR)+str(countC),image) 
        totalpixels = cv2.countNonZero(image) 
        mypixelval[count_r][count_c]= totalpixels 
        count_c += 1 
        if(count_c== lua_chon): count_r +=1; count_c=0 
        #print(mypixelval)     
    myindex=[] 
    THRESHOLD_RATIO = 0.7  # Ngưỡng chọn 70% so với số pixel cao nhất 
    danh_sach=[] 
    danh_sach_dap_an_tren_1=[] 
    for x in range(0, tong_cau_hoi_1_hop) : 
        arr= mypixelval[x] 
        print("aaa", arr) 
        max_pixels = np.max(arr) 
        threshold = max_pixels * THRESHOLD_RATIO 
        myindexval= np.where((arr>=threshold)&(arr>=1400))[0] 
        #print(len(myindexval)) 
        if len(myindexval) == 0: 
        # Không chọn đáp án 
            #print(f"Câu {x + 1}: Không chọn") 
            myindex.append(-2)  # -2 để biểu thị không chọn 
        elif len(myindexval) > 1: 
        # Chọn nhiều đáp án 
            #print(f"Câu {x + 1}: Chọn nhiều đáp án {myindexval}") 
            gia_tri= len(myindexval) 
            danh_sach.append(gia_tri) 
            if gia_tri> 1: 
                danh_sach_dap_an_tren_1.append(( myindexval.tolist())) 
            myindex.append(-1)  # -1 để biểu thị chọn nhiều 
        else: 
            # Chọn một đáp án duy nhất 
            #print(f"Câu {x + 1}: Đáp án chọn là {myindexval[0]}") 
            myindex.append(myindexval[0]) 
            #myindex.append(myindexval[0][0]) 
        #print(danh_sach) 
        #print(danh_sach_dap_an_tren_1) 
        #print("myindex",myindex) 
        #print(dap_an_1_25) 
    cham_diem_hop= [] 
    for x in range(0, tong_cau_hoi_1_hop): 
        if dap_an_cua_tung_o[x] == myindex[x]: 
 
            cham_diem_hop.append(1) 
        else: 
            cham_diem_hop.append(0) 
        #print(cham_diem_hop_1) 
    diem_hop = sum(cham_diem_hop) 
    #print(diem_hop) 
    #hien thi cac ô màu đúng sai trên hộp 
    img_hien_thi_ans=hien_thi_cau_tra_loi(anh_da_cat , myindex, cham_diem_hop, 
dap_an_cua_tung_o 
                                                    , tong_cau_hoi_1_hop, 
lua_chon,danh_sach_dap_an_tren_1, danh_sach) 
    img_hien_thi_ans_nen_den=np.zeros_like(anh_da_cat) 
    img_hien_thi_ans_nen_den1=hien_thi_cau_tra_loi(img_hien_thi_ans_nen_den , 
myindex, cham_diem_hop, dap_an_cua_tung_o 
                                                            , tong_cau_hoi_1_hop, lua_chon, 
danh_sach_dap_an_tren_1,danh_sach) 
    matrix1new= cv2.getPerspectiveTransform(ptsx2, ptsx1) 
    img_hien_thi_ans_nen_den= cv2.warpPerspective(img_hien_thi_ans_nen_den1, 
matrix1new  ,(widthimg,heightimg) ) 
    #cv2.imshow("anh tessst", img_hien_thi_ans_nen_den1) 
    #cv2.waitKey(0) 
    return img_hien_thi_ans_nen_den , diem_hop 
def cat_o_dap_an_cho_mdt_sbd(img, lua_chon): 
    rows= np.array_split(img, 10, axis=0) 
    #cv2.imshow("aaa", rows[22]) 
    boxes=[] 
    padding_tren =-2 
    padding_duoi=-3 
    padding_trai=-2 
    padding_phai=-2 
    for r in rows: 
        cols= np.array_split(r, lua_chon, axis=1) 
        for box in range(len(cols)): 
            # Tính kích thước của ô 
            box_height = cols[box].shape[0] 
            box_width = cols[box].shape[1] 
            # Tính toán các giới hạn cắt với padding 
            top = max(0, 0 - padding_tren)  # Padding ở trên 
            bottom = min(box_height, box_height + padding_duoi)  # Padding ở dưới 
            left = max(0, 0 - padding_trai)  # Padding bên trái 
            right = min(box_width, box_width + padding_phai)  # Padding bên phải  
 
            # Cắt ô với padding 
            padded_box = cols[box][top:bottom, left:right] 
            boxes.append(padded_box) 
            #boxes.append(cols[box]) 
            #cv2.imshow("aaa", cols[box]) 
            #cv2.waitKey(0) 
    return boxes 
def xu_ly_anh_o_mdt_va_sbd(anh_da_cat, lua_chon, tong_o_khoanh, ptsx2, ptsx1, widthimg, heightimg): 
    imggray_mdt = cv2.cvtColor(anh_da_cat,cv2.COLOR_BGR2GRAY) # CONVERT TO GRAYSCALE 
    imgThresh_mdt = cv2.threshold(imggray_mdt, 100, 
255,cv2.THRESH_BINARY_INV )[1] 
    #cv2.imshow("anhrproviopdddddddh", imgThresh_mdt) 
    #cv2.waitKey(0) 
    list_tung_o_trong_hop = cat_o_dap_an_cho_mdt_sbd(imgThresh_mdt, 
lua_chon) 
    mypixelval = np.zeros((tong_o_khoanh, lua_chon)) 
    count_c = 0 
    count_r = 0 
    for image in list_tung_o_trong_hop: 
        totalpixels = cv2.countNonZero(image) 
        mypixelval[count_r][count_c] = totalpixels 
        count_c += 1 
        if count_c == lua_chon:  
            count_r += 1 
            count_c = 0 
    myindex = [] 
    THRESHOLD_RATIO = 0.7  # Ngưỡng chọn 70% so với số pixel cao nhất 
    danh_sach = [] 
    danh_sach_dap_an_tren_1 = [] 
    # Thay đổi để xét theo cột 
    for y in range(0, lua_chon):  # Duyệt qua từng cột 
        arr = mypixelval[:, y]  # Lấy cột thứ y 
        print("bbb", arr) 
        max_pixels = np.max(arr) 
        threshold = max_pixels * THRESHOLD_RATIO 
        myindexval = np.where((arr >= threshold) & (arr >= 250))[0] 
        if len(myindexval) == 0: 
            # Không chọn số báo danh 
            myindex.append(-2) 
 
        elif len(myindexval) > 1: 
            # Chọn nhiều số báo danh 
            gia_tri = len(myindexval) 
            danh_sach.append(gia_tri) 
            if gia_tri > 1: 
                danh_sach_dap_an_tren_1.append(myindexval.tolist()) 
            myindex.append(-1) 
        else: 
            # Chọn một số báo danh duy nhất 
            myindex.append(myindexval[0]) 
    #print(danh_sach_dap_an_tren_1) 
    #print(danh_sach) 
    print("qqqqqqmyindex",myindex) 
    anh_nen_den=np.zeros_like(anh_da_cat) 
    sec_w= int(anh_da_cat.shape[1]/lua_chon)# chiều rộng của mỗi cột  
    sec_h= int (anh_da_cat.shape[0]/tong_o_khoanh) #chiều cao của mỗi hàng  
    dem = 0 
    for x in range(0, lua_chon): 
        myans = myindex[x]  # danh sách đáp án đã tô 
        if myans == -1:  
            ans = danh_sach[dem] 
            for i in range(ans): 
                element = danh_sach_dap_an_tren_1[dem][i] 
                cy_e = ((element) *sec_h) + sec_h//2 
                cx_e =(x*sec_w) + sec_w//2 
                cv2.circle(anh_nen_den, (cx_e,cy_e), 4, (0, 0, 255),cv2.FILLED) 
            dem=dem+1 
        cy = ((myans)*sec_h) + sec_h//2 
        cx =(x*sec_w) + sec_w//2 
        cv2.circle(anh_nen_den, (cx,cy), 4, (0,255,0),cv2.FILLED) 
    matrix1new= cv2.getPerspectiveTransform(ptsx2, ptsx1) 
    img_hien_thi_ans_nen_den= cv2.warpPerspective(anh_nen_den, matrix1new  
,(widthimg,heightimg) ) 
    #cv2.imshow("anhhhvietdeptrai", anh_nen_den) 
    return img_hien_thi_ans_nen_den, myindex  
def xu_ly_o_khi_co_mang_sbd_mdt(myindex): 
    flag=0 
    dem=0 
    number=None 
    for i in range(0, len(myindex)-1): 
        if flag==1:  
            break 
        else: 
            if myindex[i] ==-1: 
                flag = 1 
            elif myindex[i]!=-2: 
                if myindex[i+1]==-2 or myindex[i+1]==-1: 
                    #print("dãy số khoanh bị lỗi") 
                    flag = 1 
            else: 
                dem=dem+1 
                continue 
    if flag!=1: 
        loc_gia_tri = [i for i in myindex if i >= 0] 
        # Nối các số lại với nhau và chuyển đổi thành một số nguyên 
        if loc_gia_tri: 
            number = "".join(map(str, loc_gia_tri)) 
        else: 
            number = None  # Hoặc một giá trị khác tùy vào ý nghĩa của bạn khi không có giá trị hợp lệ 
            print("Không có giá trị hợp lệ")            
    return number, dem 
# Hàm chọn đường dẫn để lưu file Excel 
def get_save_path(default_file_name): 
    root = Tk() 
    root.withdraw()  # Ẩn cửa sổ chính của Tkinter 
    file_path = filedialog.asksaveasfilename( 
        defaultextension=".xlsx", 
        filetypes=[("Excel Files", "*.xlsx")], 
        initialfile=default_file_name, 
        title="Chọn nơi lưu file Excel" 
    ) 
    root.destroy()  # Đóng cửa sổ Tkinter 
    return file_path 
 
# Hàm kiểm tra hoặc tạo file Excel nếu chưa có 
def create_excel_file(file_path): 
    try: 
        # Kiểm tra nếu file đã tồn tại 
        wb = openpyxl.load_workbook(file_path) 
        print(f"File '{file_path}' đã tồn tại, sử dụng file cũ.") 
    except FileNotFoundError: 
        # Tạo file mới 
        wb = Workbook() 
        sheet = wb.active 
        sheet.title = "Ket Qua" 
        # Tạo dòng tiêu đề 
        sheet.append(["SBD", "MDT", "ĐIỂM", "ĐÁNH GIÁ"]) 
        # Định dạng tiêu đề 
        for col in sheet["1:1"]: 
            col.font = Font(bold=True) 
            wb.save(file_path) 
            print(f"File '{file_path}' đã được tạo.") 
        # Hàm cập nhật kết quả vào file Excel 
def update_excel(file_path, sbd, mdt, diem): 
    # Đánh giá kết quả 
    danh_gia = "Đạt" if diem >= 5 else "Không Đạt" 
    # Mở file Excel 
    wb = openpyxl.load_workbook(file_path) 
    sheet = wb.active 
    # Thêm dòng mới 
    sheet.append([sbd, mdt, diem, danh_gia]) 
    # Lưu lại file Excel 
    wb.save(file_path) 
    print(f"Kết quả đã được cập nhật: SBD={sbd}, MDT={mdt}, Điểm={diem}, Đánh giá={danh_gia}") 
    # Hàm chọn file 
def open_file(): 
    root = Tk() 
    root.withdraw()  # Ẩn cửa sổ chính của Tkinter 
    # Hộp thoại chọn file 
    file_path = filedialog.askopenfilename( 
    title="Chọn file để mở", 
    filetypes=[ 
    ("Excel Files", "*.xlsx;*.xls"),  # File Excel 
    ] 
    ) 
    root.destroy()  # Đóng cửa sổ Tkinter 
    # Trả về đường dẫn file hoặc None nếu không chọn 
    return file_path 
    # Hàm mở file bằng ứng dụng mặc định 
def open_selected_file(file_path): 
 
    if file_path: 
        try: 
            os.startfile(file_path)  # Chỉ hoạt động trên Windows 
            print(f"Đã mở file: {file_path}") 
        except Exception as e: 
            print(f"Không thể mở file: {e}") 
    else: 
            print("Không có file nào được chọn.") 