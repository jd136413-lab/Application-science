S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
for i in range(F0,F1,PAS):
    import time;t0=time.time();poser(i/FPS);S.render.filepath=f'{OUT}/{i:04d}.jpg';bpy.ops.render.render(write_still=True);print('IMG',i,round(time.time()-t0,1),flush=True)
from bpy_extras.object_utils import world_to_camera_view as wv
import json
R_=[]
for i in range(331):
    poser(i/60);bpy.context.view_layer.update();p=wv(S,co,Vector((TX+6.45,0,155.3)));R_.append([p.x*1280,(1-p.y)*720])
json.dump(R_,open('/tmp/fusee/point.json','w'))
