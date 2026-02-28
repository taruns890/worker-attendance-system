from ultralytics import YOLO

class PersonDetector:
    def __init__(self):
        self.model = YOLO("yolov8n.pt")

    def detect(self, frame):
        results = self.model(frame, verbose=False)
        person_boxes = []
        person_detected = False
        
        for r in results:
            for box in r.boxes:
                if int(box.cls[0]) == 0:  # Class 0 = person
                    person_detected = True
                    # Extract bounding box coordinates
                    x1, y1, x2, y2 = box.xyxy[0]
                    person_boxes.append((
                        int(x1), int(y1), int(x2), int(y2)
                    ))
        
        return person_detected, person_boxes