from ultralytics import YOLO
import cv2

model = YOLO(
    r"C:\Users\abdul\OneDrive\Desktop\group task 9\model_v2.pt"
)

 # function to get the actual_x
def get_actual_x (x1,x2,frame) :
    x_center = (x1 + x2)/2
    actual_x = x_center/frame.shape[1]  
    return actual_x


cap = cv2.VideoCapture(0) # to use the webcam

if not cap.isOpened():
    print("Cannot open webcam")
    exit()

while True:
    ret , frame = cap.read() # read the live stream
    boost = False
    actual_x = 0
    results = model.track(frame,persist=True,tracker="bytetrack.yaml") # track the class and saves its id 
    for r in results :

        box = r.boxes 

        for i in range(len(box)) : 
            
          cls = int(r.boxes.cls[i])    
          x1,y1,x2,y2 = box.xyxy[i] # determine the x and y for each class

          if cls == 0 :
           
            actual_x = get_actual_x(x1,x2,frame)
            
            

          elif cls == 1 :
              actual_x = get_actual_x(x1,x2,frame)         
              boost = True
              

          else :
             print("not detected")

        car_control = { actual_x,boost} # but the car control data in a data structure
        print(car_control)
             


    annotated_frame = results[0].plot()   # to view the bounding box and the tracking id in the frame

    cv2.imshow("webcam control", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'): # if the user press "q" the app will be ended
        break

cap.release()
cv2.destroyAllWindows()