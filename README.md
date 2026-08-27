# McQueen Race - Real-Time AI Racing Game

This is a 2D racing game built with Pygame. Instead of using a keyboard, you control Lightning McQueen using your webcam and a custom-trained YOLO model. You move your hand left or right to switch lanes, and use a gesture (peace sign) to activate Nitro.

---

## 1. Project Overview & Approach

the goal is to create a game controlled entirely by hand movement. 

* **Pygame**: Handles all game mechanics like rendering images, moving enemies, score, and collision logic.
* **OpenCV & YOLO**: Reads the webcam feed in real time and tracks the player's hand position to send control commands to the game.

---

## 2. Dataset & Model Training

We created the dataset manually by using 250 images and an epoch of 100:

* **Collecting Data**: Recorded webcam frames under different room lighting and backgrounds.
* **Labeling**: Bounding boxes were labeled into two classes:
  * `Class 0`: open-palm (moving hand left, center, or right).
  * `Class 1`: peace-sign (gesture used to activate Nitro).
* **Model Training**: Trained a YOLOv11 model on our dataset using `imgsz=640` to keep inference fast.
* **Tracking**: Integrated ByteTrack (`bytetrack.yaml`) so the model keeps tracking the same hand across frames without losing focus.

---

## 3. Game Implementation & Mechanics

* **Lane Detection**: The game splits the road into 3 lanes. We calculate the hand's center position ($X / Frame_{width}$) and map it directly to lane 0, 1, or 2.
* **Nitro Cooldown**: Activating Nitro gives McQueen temporary invincibility. We added a `nitro_cooldown = 2.0` variable so players cannot spam the boost button continuously.
* **Color Inversion Effect**: When invincibility is active, the program flips McQueen's pixel colors (`pygame.PixelArray`) to give a clear visual signal to the player.

---

## 4. Main Challenges & Bug Fixes

### Problem 1: Heavy Game Lag (Low FPS)
Running the YOLO model inside the main Pygame loop made the game lag badly because computer vision processing takes a lot of time per frame.

* **Solution**: We added **Multithreading** using Python's `threading` library. The webcam reading and YOLO detection run on a background thread, letting the main Pygame thread render smoothly at 60 FPS.

### Problem 2: Car Jumping & OpenCV Freezing
If the camera lost track of the hand for a second, `actual_x` returned zero, which made the car instantly jump to the far left lane. Also, OpenCV windows froze without event processing.

* **Solution**: We added check logic so McQueen stays in his current lane if no hand is detected, and added `cv2.waitKey(1)` to keep the camera window responsive.

---

## 5. Testing & Performance

* **Inference Speed**: Reducing the camera stream resolution to 640x480 significantly reduced lag.
* **Controls**: Hand tracking is responsive, and lane switching feels natural during gameplay.
* **Stability**: The game loop runs stably without crash issues during collisions or Nitro pickups.

---

## 6. How to Run

1. Install required packages:
   ```bash
   pip install pygame opencv-python ultralytics
    ```
2. Start the game:
   ```bash
   python main.py
   ```