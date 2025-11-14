import time
import cv2
import handtrackingmodule as htm
import math
import numpy as np
#for volume control
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume



##########################  
wCam, hCam = 1080, 480
##########################

#initialize the volume control
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(
    IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = interface.QueryInterface(IAudioEndpointVolume)

volRange = volume.GetVolumeRange()
volMax = volRange[1]
volMin = volRange[0]
#initialize the camera
cap = cv2.VideoCapture(0)
#set the width and height of the camera
cap.set(3, wCam)
cap.set(4, hCam)
pTime = 0 
detector = htm.handDetector(detectionCon=0.7)
volBar = 0
vol = 0
volPer = 0
while True:
    #cap read return two values, success(bool) and the image
    success,img = cap.read()

    img = detector.findHands(img)
    lmList = detector.findPosition(img,draw=False)
    
    #calcualte and display fps
    cTime = time.time()
    fps = 1/(cTime-pTime)
    pTime = cTime
    cv2.putText(img, str(int(fps)), (10,70), cv2.FONT_HERSHEY_PLAIN, 3, (255,0,255), 3) 
    
    if len(lmList) != 0:
        #get the tip of the thumb and the index finger
        x1,y1 = lmList[4][1], lmList[4][2]
        x2,y2 = lmList[8][1], lmList[8][2]
        #draw a circle in nbetween the cpoints
        cv2.circle(img, ((x1+x2)//2,(y1+y2)//2), 15, (255,0,0), cv2.FILLED)
        #draw a circle at the tip of the thumb and the index finger and join a line between them
        cv2.circle(img, (x1,y1), 15, (255,0,0), cv2.FILLED)
        cv2.circle(img, (x2,y2), 15, (255,0,0), cv2.FILLED)
        cv2.line(img, (x1,y1), (x2,y2), (255,0,0), 3)

        #calculate the eucledian length of the line between the thumb and the index finger
        length = math.hypot(x2-x1, y2-y1)

        #hand range is from 50 to 300
        #volume range is from -65 to 0
        #convert the length range to volume range using numpy library function
        vol = np.interp(length, [20,200], [volMin,volMax])
        volume.SetMasterVolumeLevel(vol, None)
        
        #if the length is less than 50, then the volume is down and center of the circle is green
        if length < 50:
            cv2.circle(img, ((x1+x2)//2,(y1+y2)//2), 15, (0,255,0), cv2.FILLED)

        
    #show volume bar  
    volBar = np.interp(vol,[volMin,volMax], [400,150])
    volPer = np.interp(vol,[volMin,volMax], [0,100])
    cv2.rectangle(img, (50,150), (85,400), (0,255,0), 3)
    cv2.rectangle(img, (50,int(volBar)), (85,400), (0,255,0), cv2.FILLED)
    cv2.putText(img, f'{int(volPer)}%', (40,450), cv2.FONT_HERSHEY_PLAIN, 3, (255,0,0), 3)
    cv2.imshow("Image", img)
    print(vol, volPer)
    #quit the camera by pressing 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
