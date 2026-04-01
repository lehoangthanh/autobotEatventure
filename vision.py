import cv2
import numpy as np
import subprocess
import time
from pathlib import Path
import os

from images import GameImages
gameImages = GameImages()

isDebug = False

class GameVision:
    def __init__(self, adb_path=r"sdk\\adb.exe"):
        self.adb_path = adb_path        


    def adb_tap(self, x, y):
        subprocess.run(f"{self.adb_path} shell input tap {x} {y}", shell=True)
        if isDebug:
            screen = self.get_screenshot()
            cv2.circle(screen, (x, y), 30, (0, 0, 255), 5)
            cv2.imwrite(gameImages.debugImgDir/"adb_tap.png", screen)

    def adb_long_press(self, x, y, duration_ms=3000):
        """
        Nhấn giữ tại một tọa độ.
        Dùng lệnh swipe với khoảng cách = 0 để giả lập nhấn giữ.
        duration_ms: Thời gian giữ tính bằng mili giây (3000 = 3 giây).
        """
        subprocess.run(f'"{self.adb_path}" shell input swipe {x} {y} {x} {y} {duration_ms}', shell=True)
        if isDebug:
            screen = self.get_screenshot()
            cv2.circle(screen, (x, y), 30, (0, 0, 255), 5)
            cv2.imwrite(gameImages.debugImgDir/"adb_long_press.png", screen)
        
    def get_screenshot(self):
        # Chụp màn hình qua ADB và đẩy thẳng vào RAM
        pipe = subprocess.Popen(f'{self.adb_path} exec-out screencap -p', shell=True, stdout=subprocess.PIPE)
        image_bytes = pipe.stdout.read()
        if not image_bytes: return None
        image_array = np.frombuffer(image_bytes, dtype=np.uint8)
        return cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    
    def click_target(self, screen, template_path, threshold=0.8, target_name="Mục tiêu"):
        # Đọc ảnh mẫu cần tìm (Tiền tip, Nút nâng cấp...)
        template = cv2.imread(template_path)
        if template is None:
            print(f"Lỗi: Không tìm thấy file ảnh '{template_path}'")
            return False

        # Quét ảnh mẫu trên màn hình game
        result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        if max_val >= threshold:
            h, w = template.shape[:-1]
            center_x = max_loc[0] + w // 2
            center_y = max_loc[1] + h // 2
            
            # print(f"[+] Đã tìm thấy {target_name} (Độ khớp: {max_val:.2f}) -> Đang bấm tọa độ ({center_x}, {center_y})...")
            
            # --- THÊM ĐOẠN DEBUG NÀY VÀO ---
            # Vẽ 1 cái vòng tròn đỏ chót và tâm chữ thập ngay chỗ bot định bấm
            if isDebug:
                cv2.circle(screen, (center_x, center_y), 30, (0, 0, 255), 5)
                cv2.imwrite(gameImages.debugImgDir/"click_target.png", screen)
                
            self.adb_tap(center_x, center_y)
            return True
        return False
    
    def find_and_tap_tips_advanced(self, screen):
        """
        Hàm quét tiền Tip bằng dải màu (Color Masking).
        Bạn có thể tinh chỉnh thông số lower/upper tùy theo thực tế.
        """
        # Chuyển sang HSV
        hsv = cv2.cvtColor(screen, cv2.COLOR_BGR2HSV)
        
        # Dải màu này bạn cần tinh chỉnh lại dựa trên 'tip_star.png' hoặc màu thực tế
        # Thử dải màu sáng (trắng/vàng nhạt) thay vì xanh lá nếu Tip đổi màu
        lower = np.array([0, 0, 200]) # Ví dụ dải màu cho phần màu trắng
        upper = np.array([180, 30, 255])
        
        mask = cv2.inRange(hsv, lower, upper)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        found = False
        for cnt in contours:
            area = cv2.contourArea(cnt)
            # Lọc kích thước tiền Tip
            if 1000 < area < 5000:
                M = cv2.moments(cnt)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    
                    # Kiểm tra độ tròn
                    peri = cv2.arcLength(cnt, True)
                    approx = cv2.approxPolyDP(cnt, 0.04 * peri, True)
                    
                    if len(approx) > 5:
                        print(f"🎯 [Vision] Phát hiện Tip tại: {cx}, {cy}")
                        self.adb_tap(cx, cy)
                        found = True
        return found

    def find_template(self, screen, template_path, threshold=0.8):
        """Hàm dùng chung để tìm nút Upgrade, Investor, Skip Ads..."""
        template = cv2.imread(template_path)
        if template is None: return None
        
        result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)
        
        if max_val >= threshold:
            h, w = template.shape[:-1]
            center_x = max_loc[0] + w // 2
            center_y = max_loc[1] + h // 2
            if isDebug:
                filename=os.path.splitext(os.path.basename(template_path))[0]
                cv2.circle(screen, (center_x, center_y), 30, (0, 0, 255), 5)
                cv2.imwrite(gameImages.debugImgDir/f"find_template_{filename}.png", screen)
            return (center_x, center_y, max_val)
        return None
    
    def find_template_w_color(self, screen, template_path, threshold=0.8, _r = 140, _g = 100, _b = 100):
        """
        Tuyệt chiêu: Tìm mũi tên trắng, sau đó kiểm tra xem nền của nó có phải màu Đỏ không.
        """
        template = cv2.imread(str(template_path))
        if template is None: return False
        
        # 1. Quét tìm TẤT CẢ các mũi tên trên màn hình (xanh, đỏ dính hết)
        result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)
        if max_val < threshold:
            # print(f"max_val:{max_val}")
            return False
        # Lấy tất cả các tọa độ có độ khớp vượt ngưỡng
        locations = np.where(result >= threshold)
        locations = list(zip(*locations[::-1])) 
        
        if not locations:
            # print(f"not locations")
            return False
            
        h, w = template.shape[:-1]
        
        for pt in locations:
            x, y = pt[0], pt[1]
            center_x = x + w // 2
            center_y = y + h // 2
            
            # 2. BÀI KIỂM TRA MÀU SẮC (Color Verification)
            # Chọn 1 điểm để check màu: Nằm ngay phía trên cái mũi tên trắng (để trúng cái nền màu của nút)
            check_x = center_x
            check_y = center_y - (h // 3)
            
            # OpenCV đọc màu theo thứ tự B-G-R (Blue, Green, Red)
            b = int(screen[check_y, check_x][0])
            g = int(screen[check_y, check_x][1])
            r = int(screen[check_y, check_x][2])
            
            # Nút Đỏ chuẩn thì kênh R(Red) phải rất cao, và G(Green) phải thấp
            # Nếu là nút xanh thì G sẽ rất cao, R sẽ thấp.
            if isDebug:
                filename=os.path.splitext(os.path.basename(template_path))[0]
                cv2.circle(screen, (center_x, center_y), 30, (0, 0, 255), 5)
                cv2.imwrite(gameImages.debugImgDir/f"find_template_red_only_{r}_{g}_{b}_{filename}.png", screen)      
                
                
            if r > _r and g < _g and b < _b:
                print(f"🎯 [Vision] Đã tìm đúng nút ĐỎ nâng cấp! (R:{r}, G:{g}, B:{b})")                            
                if isDebug:
                    filename=os.path.splitext(os.path.basename(template_path))[0]
                    cv2.circle(screen, (center_x, center_y), 30, (0, 0, 255), 5)
                    cv2.imwrite(gameImages.debugImgDir/f"find_template_red_only{filename}.png", screen)                  
                return (center_x, center_y, max_val)
                
        return False
    
    def find_template_w_eq_color(self, screen, template_path, threshold=0.8, _r = 140, _g = 100, _b = 100, tolerance = 10):
        """
        Tuyệt chiêu: Tìm mũi tên trắng, sau đó kiểm tra xem nền của nó có phải màu Đỏ không.
        """
        template = cv2.imread(str(template_path))
        if template is None: return False
        
        # 1. Quét tìm TẤT CẢ các mũi tên trên màn hình (xanh, đỏ dính hết)
        result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)
        
        if isDebug:
            print(f"max_val{max_val} threshold:{threshold}")
        if max_val < threshold:
            # print(f"max_val:{max_val}")
            return False
        # Lấy tất cả các tọa độ có độ khớp vượt ngưỡng
        locations = np.where(result >= threshold)
        locations = list(zip(*locations[::-1])) 
        
        if not locations:
            # print(f"not locations")
            return False
            
        h, w = template.shape[:-1]
        
        for pt in locations:
            x, y = pt[0], pt[1]
            center_x = x + w // 2
            center_y = y + h // 2
            
            # 2. BÀI KIỂM TRA MÀU SẮC (Color Verification)
            # Chọn 1 điểm để check màu: Nằm ngay phía trên cái mũi tên trắng (để trúng cái nền màu của nút)
            check_x = center_x
            check_y = center_y - (h // 3)
            
            # OpenCV đọc màu theo thứ tự B-G-R (Blue, Green, Red)
            b = int(screen[check_y, check_x][0])
            g = int(screen[check_y, check_x][1])
            r = int(screen[check_y, check_x][2])
            
            # Nút Đỏ chuẩn thì kênh R(Red) phải rất cao, và G(Green) phải thấp
            # Nếu là nút xanh thì G sẽ rất cao, R sẽ thấp.
            if isDebug:
                filename=os.path.splitext(os.path.basename(template_path))[0]
                cv2.circle(screen, (center_x, center_y), 30, (0, 0, 255), 5)
                cv2.imwrite(gameImages.debugImgDir/f"find_template_red_only_{r}_{g}_{b}_{filename}.png", screen)      
                
                
            if (abs(int(r) - _r) <= tolerance and 
            abs(int(g) - _g) <= tolerance and 
            abs(int(b) - _b) <= tolerance):
                return (center_x, center_y, max_val)
                
        return False
    
    
    def handle_ads(self):

        print("📺 Cảnh báo: Đang phát quảng cáo! Tạm dừng bot để xử lý...")
        
        # Nghỉ 30 giây cho quảng cáo chạy hết
        print("⏳ Đang chờ 5 giây...")
        time.sleep(5)
        
        for attempt in range(100):
            screen = self.get_screenshot()
            print(f"🔨 Đang phá cửa sổ quảng cáo (Lần {attempt + 1})...")
            if screen is None:
                continue

            # --- TẦNG 1: BẮN TỈA BẰNG OPENCV ---
            # Đi tìm cái nút ">>" mà bạn vừa cung cấp (Threshold 0.7 vì nền quảng cáo có thể thay đổi)
            found_skip = self.click_target(screen, gameImages.skipAdImg, threshold=0.7, target_name="skip >>")
            
            # Bạn có thể cắt thêm cái nút "X" màu trắng lưu thành 'close_ad.png' và cho bot dò luôn
            # found_close = click_target(screen, 'close_ad.png', threshold=0.7, target_name="Nút Đóng (X)")
            
            if found_skip:
                print("🎯 Đã dùng Mắt Thần bắn trúng nút Bỏ qua!")
                time.sleep(2) # Nghỉ 2s chờ nó chuyển sang lớp quảng cáo tiếp theo (nút X)
                continue      # Quay lại vòng lặp để quét tiếp
                

            found_skip2 = self.click_target(screen, gameImages.skipAd2Img, threshold=0.7, target_name="skip <<")
            if found_skip2:
                print("🎯 Đã dùng Mắt Thần bắn trúng nút Bỏ qua 2 !")
                time.sleep(2)
                continue
            
            found_skip3 = self.click_target(screen, gameImages.skipAd3Img, threshold=0.7, target_name="skip <<")
            if found_skip3:
                print("🎯 Đã dùng Mắt Thần bắn trúng nút Bỏ qua 3!")
                time.sleep(2)
                continue

            found_close = self.click_target(screen, gameImages.closeIcon, threshold=0.7, target_name="close_icon_1 x")
            print(found_close)
            if found_close:
                print("🎯 Đã dùng Mắt Thần bắn trúng nút X")
                time.sleep(2) # Nghỉ 2s chờ nó chuyển sang lớp quảng cáo tiếp theo (nút X)
                continue      # Quay lại vòng lặp để quét tiếp

            found_close2 = self.click_target(screen, gameImages.closeIcon2, threshold=0.7, target_name="close_icon_2")
            if found_close2:           
                time.sleep(2)
                continue 
            
            found_close3 = self.click_target(screen, gameImages.closeIcon3, threshold=0.7, target_name="close_icon_3")
            if found_close3:           
                time.sleep(2)
                continue 
            
            found_close4 = self.click_target(screen, gameImages.closeIcon4, threshold=0.7, target_name="close_icon_4")
            if found_close4:           
                time.sleep(2)
                continue 
                
            # --- TẦNG 2: RẢI THẢM GÓC (BACKUP TRƯỜNG HỢP OPENCV MÙ) ---
            # print("Đang xài đòn dự phòng: Rải thảm 9 điểm góc phải...")
            # cmd_right = []
            # for x in [900, 980, 1050]:
            #     for y in [50, 100, 150]:
            #         cmd_right.append(f"input tap {x} {y}")
            # subprocess.run(f'{self.adb_path} shell "{" ; ".join(cmd_right)}"', shell=True)
            time.sleep(2)
            
            # Bấm phím Back ảo phòng trường hợp văng ra Google Play
            subprocess.run(f"{self.adb_path} shell input keyevent 4", shell=True)
            
            # --- KIỂM TRA ĐÃ THOÁT CHƯA ---
            screen = self.get_screenshot()
            if screen is not None:            
                result = self.find_template(screen, gameImages.boxVaultImg, 0.8)                
                if result:
                    print("✅ Đã tiêu diệt quảng cáo thành công! Quay lại game.")
                    return
                    
            print("❌ Vẫn còn kẹt! Đang nạp lại đạn...")

        print("⚠️ Bó tay với quảng cáo này, cần bấm bằng cơm!")