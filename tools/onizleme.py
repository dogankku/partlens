import sys
import pyvista as pv
m = pv.read(sys.argv[1] if len(sys.argv)>1 else "kose_kapagi.stl")
p = pv.Plotter(off_screen=True, shape=(1,3), window_size=(2100,800))
views=[("Ic taraf - ustten (foto 2)",(0,0,1),(0,1,0)),("Ic taraf - perspektif",(0.9,-1.0,1.3),(0,0,1)),("Dis yuz (foto 1)",(0.8,-0.9,-1.4),(0,0,1))]
for i,(t,d,up) in enumerate(views):
    p.subplot(0,i); p.add_mesh(m, color="#b4bcc4", specular=0.25, ambient=0.25)
    c=m.center; p.camera.focal_point=c; p.camera.position=[c[j]+300*d[j] for j in range(3)]; p.camera.up=up
    p.reset_camera(); p.camera.zoom(0.8); p.add_text(t, font_size=13, color="black")
p.set_background("white"); p.screenshot(sys.argv[2] if len(sys.argv)>2 else "onizleme.png")
