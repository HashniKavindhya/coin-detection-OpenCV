import cv2
import numpy as np



img = cv2.imread("coins.jpg")

# convert to gray
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# blur 
blur = cv2.GaussianBlur(gray,(11,11),0)

# detect edges
edges = cv2.Canny(blur,30,150)

# find contours
contours,_ = cv2.findContours(edges,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)

print("Number of coins:",len(contours))

# draw contours
cv2.drawContours(img,contours,-1,(0,255,0),2)

cv2.imshow("Coins",img)
cv2.waitKey(0)
cv2.destroyAllWindows()