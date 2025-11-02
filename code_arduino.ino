#include <Wire.h> 
#include <LiquidCrystal.h> 
LiquidCrystal lcd(2, 3, 4 ,5 ,6 ,7); 
void setup() { 
// put your setup code here, to run once: 
    lcd.begin(16,2);  
    Serial.begin(9600); 
    lcd.clear(); 
    lcd.setCursor(0, 0); 
    lcd.print("EM CHAO THAY/CO"); 
    lcd.setCursor(0, 1); 
      lcd.print("BAI TAP LON"); 
} 
void loop() { 
  // put your main code here, to run repeatedly: 
  if (Serial.available() > 0) { 
    String input = Serial.readString();  // Đọc dữ liệu từ Python 
   // Kiểm tra nếu chuỗi là "CLEAR" thì xóa màn hình LCD 
    if (input == "CLEAR") { 
      lcd.clear(); 
      lcd.setCursor(0, 0); 
      lcd.print("LCD Cleared"); 
      delay(1000); // Hiển thị trạng thái xóa trong 1 giây 
      lcd.clear(); 
      return; 
    } 
    // Tách dữ liệu thành các phần: SBD, Mã đề thi, Điểm 
    int firstComma = input.indexOf(','); 
    int secondComma = input.indexOf(',', firstComma + 1); 
    if (firstComma > -1 && secondComma > -1) { 
      String sbd = input.substring(0, firstComma); 
      String mdt = input.substring(firstComma + 1, secondComma); 
      String diem = input.substring(secondComma + 1); 
      diem.trim(); 
      lcd.clear();  
      lcd.setCursor(0,0); 
      lcd.print("SBD:" + sbd); 
      lcd.setCursor(0,1); 
      lcd.print("MDT:" + mdt + " DIEM:" + diem); 
    } 
  } 
}