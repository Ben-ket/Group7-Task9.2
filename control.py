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
    ret, frame = cap.read()



    results = model.track(frame,persist=True,tracker="bytetrack.yaml")
    for r in results :
        print(r.boxes.xyxy.data)
        cls_id = r.boxes.cls

        for i in range(len(cls_id)) : 
            
          cls = int(r.boxes.cls[i])    

          if r.boxes.cls == 0 :
            x_center = abs((x1-x2)/2)


    annotated_frame = results[0].plot()

    cv2.imshow("webcam control", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()