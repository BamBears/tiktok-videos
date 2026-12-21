import sys, cv2, numpy as np
fs = sys.argv[2:]; out = sys.argv[1]; ims = []
for f in fs:
    im = cv2.resize(cv2.imread(f'st_{f}.jpg'), (300, 533)); cv2.putText(im, f, (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2); ims.append(im)
while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
rows = [cv2.hconcat(ims[i:i + 6]) for i in range(0, len(ims), 6)]
cv2.imwrite(out, cv2.vconcat(rows))
