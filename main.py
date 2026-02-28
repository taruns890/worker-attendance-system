import cv2
import sys
from config import CHECK_INTERVAL, CONFIDENCE_THRESHOLD
from vision.detector import PersonDetector
from vision.motion import MotionAnalyzer
from analytics.attendance import AttendanceTracker
from sheets.google_sheets import push_attendance

if len(sys.argv) < 2:
    print("Usage: python main.py input_video.mp4")
    sys.exit()

video_path = sys.argv[1]

cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS) or 30
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Initialize video writer for output.mp4
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter("output.mp4", fourcc, fps, (width, height))

detector = PersonDetector()
motion = MotionAnalyzer()
attendance = AttendanceTracker()

total_time = 0
working_time = 0
last_check_time = 0

print("🎬 Processing video...")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    total_time += 1 / fps
    current_time = total_time

    person_detected, person_boxes = detector.detect(frame)
    arc_ratio, motion_ratio = motion.analyze(frame)

    confidence = 0
    if person_detected:
        confidence += 0.3
    confidence += 0.6 * motion_ratio
    confidence += 0.5 * arc_ratio
    confidence = min(confidence, 1.0)

    current_state = confidence > CONFIDENCE_THRESHOLD

    if current_time - last_check_time >= CHECK_INTERVAL:
        last_check_time = current_time
        attendance.update(current_state, current_time)

    if current_state:
        working_time += 1 / fps

    # Draw bounding boxes around detected persons
    for x1, y1, x2, y2 in person_boxes:
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

    # Add overlay to frame
    status_text = "WORKING" if current_state else "NOT WORKING"
    status_color = (0, 255, 0) if current_state else (0, 0, 255)
    
    cv2.putText(frame,
                f"{status_text} ({round(confidence, 2)})",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                status_color,
                3)
    
    # Write frame to output video
    out.write(frame)

cap.release()
out.release()

attendance.finalize(total_time)

push_attendance(
    attendance.working_periods,
    working_time,
    total_time
)

print("✅ Output video saved as: output.mp4")
print("✅ Attendance successfully pushed to Google Sheets.")