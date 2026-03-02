import os
import cv2
os.environ['YOLO_VERBOSE'] = 'False'
from ultralytics import YOLO

class VisionDetector:
    def __init__(self, model_path="yolov8n.pt"):
        # Load the YOLO model. If not present locally, Ultralytics downloads it.
        self.model = YOLO(model_path)
    
    def process_frame(self, frame, threshold=0.60):
        # Run YOLO detection on the frame
        results = list(self.model(frame, stream=True, verbose=False))
        
        person_boxes = []
        phone_boxes = []
        phone_conf = 0.0
        
        if not results:
            return {"person": False, "cell phone": False, "phone_conf": 0.0, "annotated_frame": frame}
            
        r = results[0]
        
        for box in r.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            cls_name = self.model.names[cls_id]
            
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            
            if cls_name == 'person' and conf > 0.50:
                person_boxes.append((x1, y1, x2, y2))
            elif cls_name == 'cell phone' and conf >= threshold:
                phone_boxes.append((x1, y1, x2, y2))
                phone_conf = max(phone_conf, conf)
                
        # Phone is considered held if it is near or inside a person bounding box
        is_phone_near_person = False
        if person_boxes and phone_boxes:
            for px1, py1, px2, py2 in person_boxes:
                for fx1, fy1, fx2, fy2 in phone_boxes:
                    fcx, fcy = (fx1 + fx2) / 2, (fy1 + fy2) / 2
                    # Give a margin of 100 pixels to account for arm's length/holding position near body
                    if (px1 - 100 <= fcx <= px2 + 100) and (py1 - 100 <= fcy <= py2 + 100):
                        is_phone_near_person = True
                        break
                if is_phone_near_person:
                    break
                    
        # Annotate frame automatically
        annotated_frame = r.plot()
        
        # Determine strict logic trigger
        phone_detected = bool(person_boxes) and bool(phone_boxes) and is_phone_near_person
        
        return {
            "person": bool(person_boxes),
            "cell phone": phone_detected,
            "phone_conf": phone_conf if phone_detected else 0.0,
            "annotated_frame": annotated_frame
        }
