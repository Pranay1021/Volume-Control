import cv2
import mediapipe as mp
import time

cap = cv2.VideoCapture(0)

mpHands = mp.solutions.hands

#detect the hands
hands = mpHands.Hands() #hands only uses RGB colors

#draw the hands
mpDraw = mp.solutions.drawing_utils


#calcluate fps
pTime = 0
cTime = 0

while True:
    success, img = cap.read()
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB) #as we need RGB image
    results = hands.process(imgRGB) #process the image 

    # print(results.multi_hand_landmarks) #print the coordinates of the hand if in screen

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
             #id is the index of the fingers and lm is the landmark
             #there are 21 ids
             
            for id,lm in enumerate(handLms.landmark):
               #the landmark has x,y,z coordinates so we convert it to pixel coordinates by 
               # multiplying it with the height and width of the image
                h,w,c = img.shape
                cx,cy = int(lm.x*w), int(lm.y*h)
                print(id,cx,cy) 

                #access the specific fingerpoint ie landmark
                if id == 4:
                    cv2.circle(img, (cx,cy), 50, (255,0,255), cv2.FILLED)
                    
            #draw the landmarks
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)
    
    #calculate fps
    cTime = time.time()
    fps = 1/(cTime-pTime)
    pTime = cTime

    #display the fps
    cv2.putText(img, str(int(fps)), (10,70), cv2.FONT_HERSHEY_PLAIN, 3, (255,0,255), 3) 

    cv2.imshow("cam", img) #show the camera feed
    #close the window by pressing 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break