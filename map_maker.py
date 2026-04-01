import cv2
import subprocess
import numpy as np

table_coords = []
clone_img = None

def get_screenshot():
    pipe = subprocess.Popen(r"sdk\\adb.exe exec-out screencap -p", shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    image_bytes, err = pipe.communicate()
    
    if not image_bytes:
        print(f"❌ Lỗi ADB: {err.decode('utf-8')}")
        return None
        
    image_array = np.frombuffer(image_bytes, dtype=np.uint8)
    return cv2.imdecode(image_array, cv2.IMREAD_COLOR)

def mouse_tracker(event, x, y, flags, param):
    global clone_img, table_coords
    display_img = clone_img.copy()
    
    if event == cv2.EVENT_MOUSEMOVE:
        # Tăng độ dày nét vẽ để dễ nhìn trên ảnh gốc to
        cv2.line(display_img, (x, 0), (x, display_img.shape[0]), (0, 255, 0), 2)
        cv2.line(display_img, (0, y), (display_img.shape[1], y), (0, 255, 0), 2)
        cv2.putText(display_img, f"({x}, {y})", (x + 20, y - 20), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
        cv2.imshow("Map Maker", display_img)
        
    elif event == cv2.EVENT_LBUTTONDOWN:
        table_coords.append((x, y))
        print(f"📍 Đã chấm tọa độ bàn: ({x}, {y})")
        cv2.circle(clone_img, (x, y), 15, (0, 0, 255), -1)
        cv2.imshow("Map Maker", clone_img)

def main():
    global clone_img
    print("📸 Đang chụp màn hình từ điện thoại...")
    img = get_screenshot()
    
    if img is None:
        return
        
    clone_img = img.copy()
    
    # --- PHÉP THUẬT NẰM Ở ĐÂY ---
    # Bật chế độ WINDOW_NORMAL để cho phép co giãn cửa sổ tự do
    cv2.namedWindow("Map Maker", cv2.WINDOW_NORMAL)
    
    # Lấy kích thước gốc của ảnh (Ví dụ: 1080x2400)
    h, w = img.shape[:2]
    
    # Ép chiều cao cửa sổ xuống còn 800 pixel cho vừa màn hình PC
    display_height = 800
    display_width = int(w * (display_height / h)) # Tính toán tỷ lệ chiều ngang tương ứng
    
    # Thu nhỏ cửa sổ lại (Tọa độ bên dưới vẫn giữ nguyên gốc)
    cv2.resizeWindow("Map Maker", display_width, display_height)
    # -----------------------------
    
    cv2.setMouseCallback("Map Maker", mouse_tracker)
    
    print("\n👇 HƯỚNG DẪN: Click chuột vào các bàn. Bấm Q để thoát.")
    cv2.imshow("Map Maker", clone_img)
    
    while True:
        key = cv2.waitKey(1) & 0xFF
        if key == 27 or key == ord("q"):
            break
            
    cv2.destroyAllWindows()
    
    print("\n🗺️ BẢN ĐỒ TỌA ĐỘ CỦA BẠN ĐÃ HOÀN THÀNH:")
    print(f"tables = {table_coords}")

if __name__ == "__main__":
    main()