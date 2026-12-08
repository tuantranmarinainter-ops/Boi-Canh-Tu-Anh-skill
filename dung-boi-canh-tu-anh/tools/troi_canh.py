import sys, numpy as np, cv2
sys.stdout.reconfigure(encoding="utf-8")
A,B=sys.argv[1],sys.argv[2]
a=cv2.imread(A,0); b=cv2.imread(B,0)
W,H=360,640
a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); b=cv2.resize(b,(W,H),interpolation=cv2.INTER_AREA)
af=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.5)
ea=np.hypot(cv2.Sobel(af,cv2.CV_32F,1,0),cv2.Sobel(af,cv2.CV_32F,0,1))
flow=cv2.calcOpticalFlowFarneback(a,b,None,0.5,4,31,5,7,1.5,0)
mag=np.hypot(flow[...,0]/W*100,flow[...,1]/H*100)
w=ea>np.percentile(ea,80)
print("trôi cảnh (vùng có cạnh): trung vị %.2f%%  P90 %.2f%%  max %.2f%%"%(np.median(mag[w]),np.percentile(mag[w],90),mag[w].max()))
for r in range(4):
  row=[]
  for c in range(4):
    sl=(slice(r*H//4,(r+1)*H//4),slice(c*W//4,(c+1)*W//4)); m=w[sl]
    row.append("%+.1f,%+.1f"%(np.median(flow[...,0][sl][m])/W*100,np.median(flow[...,1][sl][m])/H*100))
  print("  ".join(row))
