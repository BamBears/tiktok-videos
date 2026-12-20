# contact sheet: python3 sheet.py out.jpg t1 t2 ...   (after cap.py still)
import sys,cv2,numpy as np
ims=[]
for s in sys.argv[2:]:
    im=cv2.resize(cv2.imread(f'/home/claude/village/st_{s}.jpg'),(360,640)); cv2.putText(im,s,(6,630),0,0.8,(0,0,255),2); ims.append(im)
while len(ims)%5: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[1],cv2.vconcat([cv2.hconcat(ims[i:i+5]) for i in range(0,len(ims),5)]))
