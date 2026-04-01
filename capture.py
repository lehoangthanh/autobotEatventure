import subprocess
import time
import cv2
import os
from pathlib import Path
debugImgDir = Path.cwd() /'debug/images'

def take_sequence_shots(num_shots=10, delay=0.3):
    print(f"📸 Bắt đầu chụp {num_shots} bức ảnh bằng phương pháp lưu SD Card...")
    
    # Tạo thư mục chứa ảnh nếu chưa có
    dataseTip = debugImgDir/"dataset_tip"
    if not os.path.exists(dataseTip):
        os.makedirs(dataseTip)

    for i in range(1, num_shots + 1):
        filename = dataseTip/ f"frame_{i}.png"
        
        # 1. Chụp và lưu ảnh vào bộ nhớ điện thoại
        subprocess.run(r"sdk\adb.exe shell screencap -p /sdcard/ad_goc.png", shell=True)
        
        # 2. Kéo ảnh từ điện thoại về thẳng thư mục dataset_tip trên PC
        # (Lưu ý: Dùng f-string để đổi tên file thành frame_1, frame_2... luôn lúc kéo về)
        subprocess.run(f"sdk\\adb.exe pull /sdcard/ad_goc.png {filename}", shell=True)
        
        # 3. Xóa file rác tạm trên điện thoại để nhẹ máy
        subprocess.run(r"sdk\adb.exe shell rm /sdcard/ad_goc.png", shell=True)
        
        # Kiểm tra nhanh xem quá trình kéo file về có thành công và ảnh có nguyên vẹn không
        if os.path.exists(filename):
            # Thử cho OpenCV đọc thử xem ảnh có bị lỗi cấu trúc không
            img = cv2.imread(filename)
            if img is not None:
                print(f"✅ Đã chụp và kéo về thành công: {filename}")
            else:
                print(f"❌ Kéo về được nhưng ảnh {filename} bị lỗi cấu trúc (OpenCV không đọc được).")
        else:
            print(f"❌ Lỗi mạng: Không tìm thấy file {filename} sau khi kéo!")
            
        # Nghỉ một chút để bắt nhịp sáng/tối tiếp theo
        time.sleep(delay)

    print("🎉 Đã chụp xong chuỗi ảnh gốc! Hãy kiểm tra thư mục 'dataset_tip'.")

if __name__ == "__main__":
    # Bạn có thể tăng số lượng ảnh chụp hoặc thay đổi thời gian chờ (delay) ở đây
    take_sequence_shots(10, 0.3)