"""Blender side: takes posed bodies and returns flat data pictures (normal, body coordinates, part id, distance, sun shadow) for inking."""
import bpy,numpy as np,os,sys,OpenEXR,tempfile
from mathutils import Matrix
class Stage:
    def __init__(s,w=2880,h=1620):
        bpy.ops.wm.read_factory_settings(use_empty=True);s.sc=sc=bpy.context.scene;s.w,s.h=w,h;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=1;c.use_adaptive_sampling=False;c.use_denoising=False;c.max_bounces=0;c.pixel_filter_type='BOX';c.filter_width=.01
        sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=w,h,100;sc.render.film_transparent=True;sc.render.use_persistent_data=False
        sc.world=bpy.data.worlds.new('w');v=bpy.context.view_layer;v.use_pass_z=True;v.use_pass_diffuse_direct=True
        for n in('N','R','I'): a=v.aovs.add();a.name=n;a.type='COLOR'
        m=s.mat=bpy.data.materials.new('m');m.use_nodes=True;N=m.node_tree;N.nodes.clear();o=N.nodes.new('ShaderNodeOutputMaterial');d=N.nodes.new('ShaderNodeBsdfDiffuse');N.links.new(d.outputs[0],o.inputs[0])
        for n,at in(('N','snrm'),('R','rest'),('I','pid')): x=N.nodes.new('ShaderNodeOutputAOV');x.aov_name=n;t=N.nodes.new('ShaderNodeAttribute');t.attribute_name=at;N.links.new(t.outputs['Vector'],x.inputs['Color'])
        l=bpy.data.lights.new('sun','SUN');l.energy=3;l.angle=0;s.sun=bpy.data.objects.new('sun',l);sc.collection.objects.link(s.sun)
        s.cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(s.cam);sc.camera=s.cam;s.cam.data.sensor_fit='VERTICAL';s.cam.data.clip_end=5000;s.ob={}
        f=sc.render.image_settings;f.media_type='MULTI_LAYER_IMAGE' if hasattr(f,'media_type') else f;f.file_format='OPEN_EXR_MULTILAYER';f.color_depth='32';s.tmp=tempfile.mkdtemp()
    def put(s,name,V,F,nrm,rest,pid):
        """V posed vertices, F polygons (kept after the first call), nrm smoothed normals, rest body-space coordinates, pid (part, who, extra)"""
        if name not in s.ob:
            me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]);me.materials.append(s.mat)
            for a in('snrm','rest','pid'): me.attributes.new(a,'FLOAT_VECTOR','POINT')
            me.attributes['rest'].data.foreach_set('vector',np.asarray(rest,'f').ravel());me.attributes['pid'].data.foreach_set('vector',np.asarray(pid,'f').ravel());o=s.ob[name]=bpy.data.objects.new(name,me);s.sc.collection.objects.link(o)
        o=s.ob[name];o.hide_render=False;me=o.data;me.vertices.foreach_set('co',np.asarray(V,'f').ravel());me.attributes['snrm'].data.foreach_set('vector',np.asarray(nrm,'f').ravel());me.update()
    def hide(s,name):
        if name in s.ob: s.ob[name].hide_render=True
    def aim(s,eye,look,fov,roll=0):
        """camera at eye facing look; fov is vertical, degrees. y is up."""
        eye,look=np.array(eye,float),np.array(look,float);z=eye-look;z/=np.linalg.norm(z);x=np.cross([0,1,0],z);x/=np.linalg.norm(x);y=np.cross(z,x);r=np.radians(roll);x,y=x*np.cos(r)+y*np.sin(r),y*np.cos(r)-x*np.sin(r)
        s.view=np.array([x,y,z]);s.eye=eye;s.foc=s.h/2/np.tan(np.radians(fov)/2)
    def shoot(s,eye,look,fov,roll=0,sun=(-.5,.75,.55)):
        s.aim(eye,look,fov,roll)
        M=np.eye(4);M[:3,:3]=s.view.T;M[:3,3]=s.eye;s.cam.matrix_world=Matrix(M.tolist());s.cam.data.angle_y=np.radians(fov)
        d=np.array(sun,float);d/=np.linalg.norm(d);a=np.cross([0,1,0],d);a/=np.linalg.norm(a);b=np.cross(d,a);M=np.eye(4);M[:3,:3]=np.array([a,b,d]).T;s.sun.matrix_world=Matrix(M.tolist())
        s.sc.render.filepath=s.tmp+'/o.exr';bpy.ops.render.render(write_still=True);out={}
        with OpenEXR.File(s.tmp+'/o.exr') as f:
            for p in f.parts:
                for k,c in p.channels.items(): out[k.split('.',1)[-1] if '.' in k else k]=c.pixels
        return out
    def project(s,P):
        q=(np.asarray(P)-s.eye)@s.view.T;return np.stack([s.w/2+q[...,0]/-q[...,2]*s.foc,s.h/2-q[...,1]/-q[...,2]*s.foc,-q[...,2]],-1)
