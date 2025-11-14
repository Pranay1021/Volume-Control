import cv2
import mediapipe as mp
import time

class handDetector():
    def __init__(self, mode=False, maxHands=2, detectionCon=0.5, trackCon=0.5, complexity=1):
        self.mode = mode
        self.maxHands = maxHands
        self.detectionCon = detectionCon
        self.trackCon = trackCon
        self.complexity = complexity
        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(static_image_mode=self.mode,
                                        max_num_hands=self.maxHands,
                                        min_detection_confidence=self.detectionCon,
                                        min_tracking_confidence=self.trackCon,
                                        model_complexity=self.complexity)
        self.mpDraw = mp.solutions.drawing_utils
        
    def findHands(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB) #as we need RGB image
        self.results = self.hands.process(imgRGB) #process the image 
    
        if self.results.multi_hand_landmarks:
            for handLms in self.results.multi_hand_landmarks:
                if draw:
                    self.mpDraw.draw_landmarks(img, handLms, self.mpHands.HAND_CONNECTIONS)
        return img
    
    def findPosition(self, img, handNo=0, draw=True):
        lmList = []
        if self.results.multi_hand_landmarks:
            myHand = self.results.multi_hand_landmarks[handNo]
            for id,lm in enumerate(myHand.landmark):
                #the landmark has x,y,z coordinates so we convert it to pixel coordinates by 
                # multiplying it with the height and width of the image
                h,w,c = img.shape
                cx,cy = int(lm.x*w), int(lm.y*h)
                lmList.append([id,cx,cy])
                if draw:
                    cv2.circle(img, (cx,cy), 10, (255,0,255), cv2.FILLED)
        return lmList


def main():
    cap = cv2.VideoCapture(0)

    detector = handDetector()
    while True:
        success, img = cap.read()
        img = detector.findHands(img)
        lmList = detector.findPosition(img)
        # lmList2 = detector.findPosition(img, 1)
        #calcluate fps
        pTime = 0
        cTime = 0    
        cTime = time.time()
        fps = 1/(cTime-pTime)
        pTime = cTime

        #display the fps
        cv2.putText(img, str(int(fps)), (10,70), cv2.FONT_HERSHEY_PLAIN, 3, (255,0,255), 3) 

        cv2.imshow("cam", img) #show the camera feed
        #close the window by pressing 'q'
        if len(lmList) != 0:
                print(lmList[4])    
        # if len(lmList2) != 0:
        #         print(lmList2[4])

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
     
if __name__ == "__main__": #this only runs if this file is run directly not when file imported
    main()