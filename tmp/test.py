import cv2
import numpy as np
import os
import pytesseract
import re
from PIL import Image

#image = Image.open("test.png").convert("RGBA")
#text = pytesseract.image_to_string(image, lang="eng")
#print(text)

img = cv2.imread("timer.png")

fill_color = (0, 0, 0)
h, w = img.shape[:2]
mask = np.zeros((h+2, w+2), np.uint8)
cv2.floodFill(img, mask, (0, 0), fill_color, loDiff=(30, 30, 30), upDiff=(30, 30, 30))

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, thresh = cv2.threshold(gray, 175, 255, cv2.THRESH_BINARY_INV)
kernel = np.ones((2,2), np.uint8)
dilated = cv2.dilate(thresh, kernel, iterations=1)

# Optionnel : fond rouge pour améliorer contraste
#red_bg = np.full_like(img, (0,0,255))  # BGR
#mask_inv = cv2.bitwise_not(dilated)
#bg_colored = cv2.bitwise_and(red_bg, red_bg, mask=mask_inv)
#text_only = cv2.bitwise_and(img, img, mask=dilated)
#final = cv2.add(text_only, bg_colored)

cv2.imwrite("timer_ex.png", dilated)

#cv2.imwrite("timer_ex.png", img)

image = Image.open("timer_ex.png").convert("RGBA")
text = pytesseract.image_to_string(image, config=r"--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789:")
#representation: [str] = text.strip()
print(text.strip())
