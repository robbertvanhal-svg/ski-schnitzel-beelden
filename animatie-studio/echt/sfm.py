import pycolmap as C, cv2, glob, os, shutil, numpy as np
print(C.__version__)
os.makedirs('fc',exist_ok=True)
cl=cv2.createCLAHE(6.,(12,12))
for f in glob.glob('fr/*.jpg'):
    g=cv2.imread(f,0); cv2.imwrite('fc/'+os.path.basename(f),cl.apply(g),[1,97])
if os.path.exists('d.db'): os.remove('d.db')
r=C.ImageReaderOptions(); r.camera_model='SIMPLE_RADIAL'; r.camera_params='1000,360,640,0'
e=C.FeatureExtractionOptions(); e.sift.max_num_features=8000; e.sift.peak_threshold=.0025
C.extract_features('d.db','fc',camera_mode=C.CameraMode.SINGLE,reader_options=r,extraction_options=e)
p=C.SequentialPairingOptions(); p.overlap=12; p.quadratic_overlap=False
C.match_sequential('d.db',pairing_options=p)
shutil.rmtree('sp',ignore_errors=True); os.makedirs('sp')
o=C.IncrementalPipelineOptions()
R=C.incremental_mapping('d.db','fc','sp',o)
for k,m in R.items(): print(k,m.summary()); print([c.params for c in m.cameras.values()])
