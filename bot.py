import subprocess
import time
import cv2

from pathlib import Path

from vision import GameVision
bot_vision = GameVision()

from event import GameEvent
bot_event = GameEvent()

from images import GameImages
gameImages = GameImages()

imgDir = Path.cwd() /'assets/images'



# --- VÒNG LẶP CHÍNH ---
if __name__ == "__main__":
    print("🤖 BOT EATVENTURE (GITHUB PRO MAX) ĐÃ KHỞI ĐỘNG!")
    
    try:
        loop_count = 0
        while True:
            current_screen = bot_vision.get_screenshot()
            if current_screen is None: continue
            
            eventCloseIcon = bot_vision.find_template(current_screen, gameImages.closeIcon)
            if eventCloseIcon:
                bot_vision.click_target(current_screen, gameImages.closeIcon, threshold=0.85, target_name="closeIcon")
                time.sleep(1)
                
            upgrade = bot_vision.find_template(current_screen, gameImages.boxVaultImg, 0.6)                     
            if not upgrade:
                bot_vision.handle_ads()
                continue
            
            


            # bot_vision.click_target(current_screen, bot_vision.tipStarImg, threshold=0.85, target_name="Tiền Tip")
            # bot_vision.click_target(current_screen, gameImages.continueImg, threshold=0.85, target_name="Continue")
            #    
            
            bot_event.boost(current_screen) 
            bot_event.fly(current_screen)
            
            bot_event.whileYouWereAway()
            bot_event.offlineEarnings()
                    
            # bot_event.upgradeMechain()         
            bot_event.upgradeMechain2()         
            
            bot_event.openBox()
            bot_event.newFood(current_screen)
            bot_event.upgrade(current_screen)
            
            
            loop_count += 1
            time.sleep(1) 
            
    except KeyboardInterrupt:
        print("\n🛑 ĐÃ TẮT BOT!")