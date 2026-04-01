import subprocess
from pathlib import Path
debugImgDir = Path.cwd() /'debug/images'
if __name__ == "__main__":
    fileName = debugImgDir/'capture_now.png'
    subprocess.run(r"sdk\\adb.exe shell screencap -p /sdcard/capture_now.png", shell=True)               
    subprocess.run(f"sdk\\adb.exe pull /sdcard/capture_now.png {fileName}", shell=True)    
    subprocess.run(r"sdk\adb.exe shell rm /sdcard/capture_now.png", shell=True)