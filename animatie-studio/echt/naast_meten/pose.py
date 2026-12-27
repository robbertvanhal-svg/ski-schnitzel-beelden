import torch,numpy as np,sys
from PIL import Image
from transformers import AutoProcessor,RTDetrForObjectDetection,VitPoseForPoseEstimation
torch.set_num_threads(3)
dp=AutoProcessor.from_pretrained('PekingU/rtdetr_r18vd_coco_o365'); dm=RTDetrForObjectDetection.from_pretrained('PekingU/rtdetr_r18vd_coco_o365').eval()
pp=AutoProcessor.from_pretrained('usyd-community/vitpose-base-simple'); pm=VitPoseForPoseEstimation.from_pretrained('usyd-community/vitpose-base-simple').eval()
prev=None; U=[]
with torch.inference_mode():
  for i in range(0,690,2):
    im=Image.open(f'b/{i+1:04d}.jpg'); W,H=im.size
    if prev is not None:                                   # uitsnede rond de vorige plek: kleine figuur wordt groter
        x0,y0,x1,y1=prev; c=((x0+x1)/2,(y0+y1)/2); s=max(2.6*(y1-y0),200); a=[max(0,int(c[0]-s/2)),max(0,int(c[1]-s/2)),min(W,int(c[0]+s/2)),min(H,int(c[1]+s/2))]
    else: a=[0,0,W,H]
    cr=im.crop(a); r=dp.post_process_object_detection(dm(**dp(images=cr,return_tensors='pt')),target_sizes=[(cr.height,cr.width)],threshold=.35)[0]
    B=[(b+torch.tensor([a[0],a[1]]*2)).tolist()+[float(s_)] for b,l,s_ in zip(r['boxes'],r['labels'],r['scores']) if int(l)==0]
    if not B: U.append([i]+[np.nan]*56); continue
    if prev is None: b=max(B,key=lambda q:(q[2]-q[0])*(q[3]-q[1]))
    else: b=min(B,key=lambda q:abs((q[0]+q[2])/2-c[0])+abs((q[1]+q[3])/2-c[1])+abs((q[3]-q[1])-(prev[3]-prev[1]))-20*q[4])
    prev=b[:4]; bx=[[b[0],b[1],b[2]-b[0],b[3]-b[1]]]
    k=pp.post_process_pose_estimation(pm(**pp(im,boxes=[bx],return_tensors='pt')),boxes=[bx])[0][0]
    U.append([i]+b+np.c_[k['keypoints'].numpy(),k['scores'].numpy()].ravel().tolist())
    if i%60==0: print(i,[round(q) for q in b[:4]],round(b[4],2),flush=True)
np.save('pose.npy',np.array([u if len(u)==57 else (u+[np.nan]*57)[:57] for u in U]))
