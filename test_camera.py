import cv2
cam = cv2.VideoCapture(1, cv2.CAP_ANY)
print("isOpened:", cam.isOpened())
ret, frame = cam.read()
print("read ok:", ret, "frame is None:", frame is None)
cam.release()