import cv2,numpy as np,onnxruntime as ort
im=cv2.imread('/root/.claude/uploads/449cc875-f0f8-506b-8250-1b2880abbd8e/a9956ac5-image.png')
print(im.shape)
r=np.where(im.max(2).mean(1)>12)[0];print(r[0],r[-1])
im=im[r[0]+2:r[-1]-1];cv2.imwrite('art.png',im);h,w=im.shape[:2];print(w,h)
s=ort.InferenceSession('isnet.onnx')
x=cv2.cvtColor(cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).astype('f4')/255
x=(x-np.array([.485,.456,.406],'f4')).transpose(2,0,1)[None]
m=s.run(None,{s.get_inputs()[0].name:x})[0][0,0]
m=(m-m.min())/(m.max()-m.min());m=cv2.resize(m,(w,h));cv2.imwrite('mask.png',m*255)
g=np.full_like(im,(0,255,0));p=(im*m[...,None]+g*(1-m[...,None])).astype('u1')
cv2.imwrite('chk.png',np.hstack([im,p]))
