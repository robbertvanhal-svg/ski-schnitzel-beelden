import pycolmap as C, shutil, os, sys
f=float(sys.argv[1]) if len(sys.argv)>1 else 1000
shutil.rmtree('sp',ignore_errors=True); os.makedirs('sp')
o=C.IncrementalPipelineOptions(); m=o.mapper
m.init_max_forward_motion=1.0; m.init_min_tri_angle=2.; m.init_min_num_inliers=60; m.abs_pose_min_num_inliers=20; m.abs_pose_min_inlier_ratio=.12
m.filter_min_tri_angle=.4; o.triangulation.min_angle=.5
o.ba_refine_focal_length=True; o.ba_refine_extra_params=False
o.min_model_size=20; o.ba_global_frames_ratio=1.3; o.ba_global_points_ratio=1.3; o.ba_global_max_num_iterations=25; o.ba_global_max_refinements=2; o.multiple_models=False
R=C.incremental_mapping('d.db','fc','sp',o)
for k,r in R.items(): print(k,r.summary()); print([c.params for c in r.cameras.values()])
