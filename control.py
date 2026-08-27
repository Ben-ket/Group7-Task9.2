from ultralytics import YOLO
import cv2

model = YOLO(
    r"C:\Users\abdul\OneDrive\Desktop\group task 9\Group7-Task9.2\model_v1.pt"
)

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open webcam")
    exit()

while True:
    ret , frame = cap.read()
    boost = False
    results = model.track(frame,persist=True,tracker="bytetrack.yaml")
    for r in results :
        print(r.boxes.xyxy.data)
        box = r.boxes

        for i in range(len(box)) : 
            
          cls = int(r.boxes.cls[i])    
          x1,y1,x2,y2 = box.xyxy[i]

          if cls == 0 :
            x_center = (x1 + x2)/2
            actual_x = x_center/frame.shape[1]          
            print(actual_x)
            boost = False
            print(boost)

          elif cls == 1 :
              x_center = (x1 + x2)/2
              actual_x = x_center/frame.shape[1]          
              print(actual_x)
              boost = True
              print (boost)

          else :
             print("not detected")


    annotated_frame = results[0].plot()

    cv2.imshow("webcam control", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()