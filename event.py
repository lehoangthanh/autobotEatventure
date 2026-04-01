from pathlib import Path
import time
from vision import GameVision
bot_vision = GameVision()

from images import GameImages
gameImages = GameImages()



class GameEvent:
    def __init__(self, adb_path=r"sdk\\adb.exe"):
        self.adb_path = adb_path
        
    def whileYouWereAway(self):
        print("whileYouWereAway")
        screen = bot_vision.get_screenshot()
        template = bot_vision.find_template(screen, gameImages.wywaImg)
        if not template:
            return None
        claimBtn = bot_vision.find_template(screen, gameImages.wywaImg)
        if claimBtn:
            bot_vision.click_target(screen, gameImages.wywaImg, 0.8, "whileYouWereAway: claim")
        else:
            bot_vision.click_target(screen, gameImages.closeIcon, 0.8, "whileYouWereAway: close")
        return None
    
    def offlineEarnings(self):
        print("offlineEarnings")
        screen = bot_vision.get_screenshot()
        template = bot_vision.find_template(screen, gameImages.offEarningImg)
        if not template:
            return None
        bot_vision.click_target(screen, gameImages.collectx2Img, 0.8, "offlineEarnings: collectx2")
        
    def fly(self, current_screen):
        print("Fly Event")
        fly = bot_vision.find_template_w_eq_color(current_screen,gameImages.flyImg, 0.6, 77, 190, 255)
        if not fly:
            return False
        bot_vision.adb_tap(fly[0], fly[1])
        time.sleep(1)
        current_screen = bot_vision.get_screenshot()
        bot_vision.click_target(current_screen, gameImages.btnUpgradeMachineImg, threshold=0.80, target_name="flyNowImg")
        time.sleep(10)
        current_screen = bot_vision.get_screenshot()
        bot_vision.click_target(current_screen, gameImages.openImg, threshold=0.80, target_name="flyOpenImg")
        
        
    def boost(self,current_screen):
        print("Boost Event")
        boost = bot_vision.find_template_w_eq_color(current_screen,gameImages.boostImg,0.85, 255, 0, 0)
        if not boost:
            return None
        bot_vision.adb_tap(boost[0], boost[1])
        
    def newFood(self, current_screen):
        print("newFood Event")
        newFood = bot_vision.find_template_w_eq_color(current_screen,gameImages.newFoodImg, 0.8, 224, 224, 223)    
        if not newFood:            
            newFood = bot_vision.find_template_w_eq_color(current_screen,gameImages.newFoodImg, 0.4, 243, 225, 202)    
        if not newFood:
            return None
        bot_vision.adb_tap(newFood[0], newFood[1])
        time.sleep(1)
        
        current_screen = bot_vision.get_screenshot()
        btnAccept = bot_vision.find_template_w_eq_color(current_screen,gameImages.btnUpgradeMachineImg, 0.8, 59,153, 206)   
        if btnAccept:   
            bot_vision.adb_tap(btnAccept[0], btnAccept[1])
        
    def upgradeMechain(self):
        print("upgradeMechain")
        screen = bot_vision.get_screenshot()
        upgradeTemp = bot_vision.find_template_w_color(screen, gameImages.upgradeMachineImg)
        if not upgradeTemp:
            return None
        bot_vision.adb_tap(upgradeTemp[0], upgradeTemp[1]+20)         
        time.sleep(1)
        screen = bot_vision.get_screenshot()
        btnUpgrade = bot_vision.find_template(screen, gameImages.btnUpgradeMachineImg)
        
        while True:
            time.sleep(0.5)
            bot_vision.adb_long_press(btnUpgrade[0], btnUpgrade[1]+2)
            screen = bot_vision.get_screenshot()
            updateFull = bot_vision.find_template(screen, gameImages.btnUpgradeMachineFullImg)
            if updateFull:
                break
        time.sleep(1)
        bot_vision.adb_tap(upgradeTemp[0]/2,upgradeTemp[1])
        
    def upgradeMechain2(self):
        print("upgradeMechain 2")
        screen = bot_vision.get_screenshot()
        upgradeTemp = bot_vision.find_template_w_eq_color(screen, gameImages.upgradeMachine2Img, 0.8, 255, 124, 118, 5)
        if not upgradeTemp:
            upgradeTemp = bot_vision.find_template_w_eq_color(screen, gameImages.upgradeMachine2Img, 0.8, 255, 244, 244, 10)
        if not upgradeTemp:
            return None
        bot_vision.adb_tap(upgradeTemp[0], upgradeTemp[1]+20)         
        time.sleep(0.2)
        screen = bot_vision.get_screenshot()
        btnUpgrade = bot_vision.find_template_w_eq_color(screen, gameImages.btnUpgradeMachineImg, 0.8, 73, 185, 250, 5)
        if not btnUpgrade:
            return None
       
        while True:
            bot_vision.adb_long_press(btnUpgrade[0], btnUpgrade[1]+2, 1000)
            screen = bot_vision.get_screenshot()
            updateFull = bot_vision.find_template_w_eq_color(screen, gameImages.btnUpgradeMachineFullImg, 0.8,204,204,202)
            if updateFull:
                break        
        time.sleep(0.5)
        bot_vision.adb_tap(1065, 2226)
    
    def openBox(self):
        print("openBox")  
        screen = bot_vision.get_screenshot()    
        box = bot_vision.find_template_w_eq_color(screen, gameImages.boxImg, 0.6, 255, 0, 0)  
           
        if not box:       
            box = bot_vision.find_template_w_eq_color(screen, gameImages.box2Img, 0.49, 244, 197, 122, 20)  
        if not box:
            box = bot_vision.find_template_w_eq_color(screen, gameImages.box2Img, 0.49, 140, 94, 56, 20)  
        if not box:
            box = bot_vision.find_template_w_eq_color(screen, gameImages.box2Img, 0.49, 255, 221, 171, 20)  
        if not box:
            box = bot_vision.find_template_w_eq_color(screen, gameImages.box2Img, 0.49, 255, 241, 166, 20)  
        if not box:
            box = bot_vision.find_template_w_eq_color(screen, gameImages.box2Img, 0.49, 255, 226, 139, 20)      
        if not box:
            return None
        bot_vision.adb_tap(box[0], box[1])
        
    def upgrade(self, screen):
        print("upgrade")  
        upgrade = bot_vision.find_template_w_eq_color(screen, gameImages.upgradeBtn2Img, 0.8, 75,190,255)
        if not upgrade:
            return None
          
        bot_vision.adb_tap(upgrade[0], upgrade[1])  
        while True:
            time.sleep(0.5)
            screen = bot_vision.get_screenshot()
            btnUpgrade = bot_vision.find_template_w_eq_color(screen, gameImages.btnUpgradeMachine2Img, 0.85, 231, 150, 65)
            if not btnUpgrade:
                bot_vision.click_target(screen, gameImages.closeIcon, 0.8, 'Event Close Icon')
                break
            bot_vision.adb_tap(btnUpgrade[0], btnUpgrade[1]+2)