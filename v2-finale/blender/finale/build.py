"""A moon road on the river. Metres, Z up, camera looking north (+Y)."""
from math import cos, sin, pi, exp
from random import Random
import bpy
from mathutils import noise, Vector
import stage as st

rng = Random(260128)


def mesh(name, verts, faces, mat, smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.materials.append(mat)
    if smooth:
        data.polygons.foreach_set('use_smooth',[True]*len(faces))
    return st.obj(name,data=data)


def grid(name, rows, mat, smooth=True):
    n=len(rows[0])
    faces=[(i,i+1,i+1+n,i+n) for i in range((len(rows)-1)*n) if (i+1)%n]
    return mesh(name,[v for row in rows for v in row],faces,mat,smooth)


class Shader:
    def __init__(self,name):
        self.mat=bpy.data.materials.new(name)
        self.mat.cycles.emission_sampling='NONE'
        self.tree=self.mat.node_tree
        self.tree.nodes.clear()
        self.position=self.node('NewGeometry').outputs['Position']
        self.height=self.node('SeparateXYZ',self.position).outputs[2]

    def node(self,kind,*args):
        n=self.tree.nodes.new('ShaderNode'+kind)
        for socket,arg in zip(n.inputs,args):
            if isinstance(arg,bpy.types.NodeSocket):
                self.tree.links.new(arg,socket)
            elif arg is not None:
                socket.default_value=arg
        return n

    def math(self,operation,*args):
        n=self.node('Math',*args)
        n.operation=operation
        return n.outputs[0]

    def vector(self,operation,*args):
        n=self.node('VectorMath',*args)
        n.operation=operation
        return n.outputs[1 if operation in ('LENGTH','DISTANCE') else 0]

    def ramp(self,value,*colors):
        n=self.node('ValToRGB',value)
        stops=n.color_ramp.elements
        stops.remove(stops[1])
        for i,(pos,color) in enumerate(colors):
            point=stops.new(pos) if i else stops[0]
            point.position=pos
            point.color=st.rgb(color) if isinstance(color,str) else (tuple(color) if len(color)==4 else (*color,1))
        return n.outputs[0]

    def mix(self,fac,a,b):
        return self.node('MixRGB',fac,a,b).outputs[0]

    def texture(self,scale,speed,detail=5):
        xyz=self.vector('MULTIPLY',self.position,scale)
        move=self.node('VectorMath',xyz,(0,0,0))
        move.operation='ADD'
        st.key(move.inputs[1],1,default_value=(0,0,0))
        # Leave room beyond the cut so the current still moves at the last frame.
        st.key(move.inputs[1],360,default_value=tuple(2*v for v in speed))
        n=self.node('TexNoise',move.outputs[0])
        n.inputs['Scale'].default_value=1
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.62
        return n.outputs[0]

    def finish(self,shade):
        out=self.node('OutputMaterial',shade)
        # Arrange upstream columns so materials can be inspected after reopening.
        cols={}
        def visit(node,level):
            if cols.get(node,-1)>=level:
                return
            cols[node]=level
            for inp in node.inputs:
                for link in inp.links:
                    visit(link.from_node,level+1)
        visit(out,0)
        for depth in set(cols.values()):
            for i,node in enumerate(n for n,v in cols.items() if v==depth):
                node.location=(-330*depth,-610*i)
        return self.mat


def sky():
    st.group('01 • Moon and high cirrus')
    s=Shader('Twilight • lunar highlands and cloud banks')
    z=s.math('MULTIPLY',s.height,1/2500)
    air=s.ramp(z,(0,'ffc592'),(.035,'d49c89'),(.09,'57789a'),(.20,'254265'),(.34,'0c1838'),(.55,'030916'))
    d=s.math('MULTIPLY',s.vector('DISTANCE',s.position,(475,2500,386)),1/2500)
    halo=s.ramp(d,(0,(3,3,2)),(.041,(1.2,1.1,.8)),(.056,(.48,.53,.58)),(.09,(.18,.24,.31)),(.18,(.038,.063,.1)),(.39,(0,0,0)))
    air=s.vector('ADD',air,halo)
    craters=s.texture((.026,.03,.021),(0,0,0),7)
    maria=s.ramp(craters,(.27,(1.1,1.2,1.3)),(.46,(2.3,2.1,1.7)),(.55,(5,4.4,3.2)),(.8,(8,7.5,6)))
    disk=s.ramp(d,(.042,'ffffff'),(.0426,'000000'))
    lit=s.mix(disk,air,maria)
    # Wind stretches the cloud bases, the edges catch light from behind.
    clouds=s.texture((.0029,.003,.014),(-.12,0,0),8)
    thick=s.ramp(clouds,(.43,'000000'),(.54,'aeaeae'),(.60,'f4f4f4'),(.67,'ffffff'))
    cloudlight=s.ramp(z,(0,'956968'),(.09,'334565'),(.27,'09152d'),(.55,'050b19'))
    edge=s.ramp(clouds,(.4,'ffffff'),(.53,'dcdcdc'),(.61,'414141'),(.7,'141414'))
    bank=s.vector('ADD',cloudlight,s.vector('MULTIPLY',edge,halo))
    sky=s.mix(thick,lit,bank)
    ceiling=s.finish(s.node('Emission',sky,1).outputs[0])
    grid('Lunar vault',[[(-4300,2500,z),(4300,2500,z)] for z in (-300,2500)],ceiling)
    sun=bpy.data.lights.new('Moon • grazing rim','SUN')
    sun.energy=2.8
    sun.angle=.025
    sun.color=(.73,.85,1)
    sun.specular_factor=0
    st.obj('Moonlight',data=sun).rotation_euler=Vector((-.27,1,-.20)).to_track_quat('-Z','Y').to_euler()


def hillside(distance, shadow, mist, air):
    """Matte rock, with a height falloff broken by banks of low cloud."""
    s = Shader(f'Mist • {distance} m')
    stone = s.texture((.056, .048, .056), (0, 0, 0), 5)
    albedo = s.ramp(stone, (.21, '0b1826'), (.54, '26394a'), (.84, '445663'))
    rock = s.node('BsdfDiffuse', albedo, .95).outputs[0]
    # Start from a different depth tint for each ridge. Valleys pick up
    # scattered light from below the cloud deck, high crests stay clear.
    cloud = s.texture((.009, .011, .087), (-.065, 0, 0), 5)
    bank = s.texture((.003, .006, .02), (-.04, 0, 0), 3)
    altitude = s.math('MULTIPLY', s.height, 1 / (10 + .032 * distance))
    density = s.math('ADD', s.math('MULTIPLY', cloud, .82), bank)
    level = s.math('SUBTRACT', density, altitude)
    scatter = s.ramp(level, (.05, shadow), (.88, mist), (1, '9b9197'))
    variation = s.ramp(bank, (.26, (.69,.72,.78)), (.72, (1.15,1.16,1.18)))
    haze = s.node('Emission', s.vector('MULTIPLY', scatter, variation), 1).outputs[0]
    return s.finish(s.node('MixShader', air, rock, haze).outputs[0])


def ranges():
    st.group('02 • Gorge, overlapping spurs and river mist')
    # Northing of crest, relief, river bend and half-width of the floodplain.
    # The foothills only enter from the sides. The far saddles cross the view.
    ridges = [
        (2160, 133, .10, -.16, '7e8499', 'b6a1a3', .82),
        (1650, 122, -.07, -.06, '62728e', 'a59199', .73),
        (1220, 101, .16, .055, '485b74', '958693', .62),
        (850, 78, -.05, .15, '273c55', '758094', .52),
        (550, 49, .15, .30, '16293a', '4c6478', .40),
        (320, 23, -.085, .39, '091928', '364859', .24),
    ]
    for layer, (distance, relief, bend, width, shadow, mist, air) in enumerate(ridges):
        mat = hillside(distance, shadow, mist, air)
        rows = []
        for j in range(65):
            y = j / 64
            row = []
            for i in range(481):
                x = (i - 240) / 320
                # Offset the watershed and erode side channels at three scales.
                u = x + .05 * sin(9*x + 3*y + layer)
                v = y + .09 * cos(18*x - layer)
                folded = noise.fractal(Vector((u*7, v*1.8, 9.27*layer)), .81, 2.1, 6)
                cut = noise.fractal(Vector((x*23 + y*1.8, y*2, 7.67*layer)), .79, 2.04, 5)
                crest = .85 + .44*folded - .20*abs(cut) + .15*sin(16*u + 4*layer)
                channel = st.ease((abs(x - bend) - width + .05*folded) / .24)
                slope = 1 - ((v - .64) / .54)**2
                z = relief * (crest*channel*slope - .085)
                north = distance * (.67 + .51*y + .035*sin(13*x+layer))
                row.append((distance*x, north, z))
            rows.append(row)
        grid(f'Ridge {layer+1} • {distance} m', rows, mat)


def water():
    st.group('03 • Current and travelling capillary waves')
    s=Shader('Silver path • two swells and expanding rings')
    swell=s.texture((.55,2.4,.4),(.38,-1.7,0),3)
    breeze=s.texture((3.1,13,1),(-1.6,3,0),2)
    waves=s.math('ADD',swell,s.math('MULTIPLY',breeze,.13))
    d=s.vector('DISTANCE',s.position,(.35,2.03,0))
    phase=s.node('Value').outputs[0]
    st.key(phase,1,default_value=.38)
    st.key(phase,300,default_value=3.1)
    offset=s.math('SUBTRACT',d,phase)
    envelope=s.math('EXPONENT',s.math('MULTIPLY',s.math('MULTIPLY',offset,offset),-17))
    ring=s.math('SINE',s.math('MULTIPLY',offset,53))
    height=s.math('ADD',waves,s.math('MULTIPLY',.11,s.math('MULTIPLY',ring,envelope)))
    bump=s.node('Bump')
    bump.inputs['Distance'].default_value=.015
    s.tree.links.new(height,bump.inputs['Height'])
    reflect=s.node('BsdfAnisotropic')
    cloud=s.texture((.010,.006,.018),(.03,.012,0),3)
    cloudtone=s.ramp(cloud,(.20,'506b82'),(.46,'708ea5'),(.68,'91afc0'),(.86,'aec5cc'))
    reflect.inputs['Color'].default_value=(.48,.65,.79,1)
    s.tree.links.new(cloudtone,reflect.inputs['Color'])
    reflect.inputs['Roughness'].default_value=.053
    s.tree.links.new(bump.outputs[0],reflect.inputs['Normal'])
    mat=s.finish(reflect.outputs[0])
    rows=[]
    for j in range(261):
        y=exp(j*.03)-7
        row=[]
        for i in range(161):
            x=(i/80-1)*(6+abs(y)*.77)
            z=.004*sin(2*x+3*y)+.006*cos(4*y-.8*x)+.004*sin(8*y+x)
            row.append((x,y,z))
        rows.append(row)
    grid('River',rows,mat)


def sampan():
    st.group('04 • One light on a sampan')
    wood=st.mat('Cedar','402521')
    cloth=st.mat('Rain cape','241f26')
    lamp=st.emit('Amber silk','ff9137',9)
    flame=st.emit('Flame','fff4d6',17)
    hull=st.obj('Drift')
    for frame in range(1,302,6):
        st.key(hull,frame,location=(-8+.004*frame,39,.033*sin(frame*.094)),rotation_euler=(.023*sin(frame*.082),.016*cos(frame*.067),-.17))
    rows=[]
    for i in range(-20,21):
        x=i/20
        w=.89*(1-.89*x*x)
        rows.append([(x*3.6,a*w,b+.46*x**4) for a,b in [(-1,.37),(-.6,-.19),(.6,-.19),(1,.37)]])
    grid('Planked hull',rows,wood).parent=hull
    for side in (0,-1):
        st.wire([row[side] for row in rows],.055,wood,hull)
    for x in (-1.9,-1.2,-.5):
        st.wire([(x,.76*cos(i*pi/20),.31+.94*sin(i*pi/20)) for i in range(21)],.044,wood,hull)
    grid('Reed awning',[[(x,.74*cos(i*pi/20),.31+.93*sin(i*pi/20)) for i in range(21)] for x in (-1.87,-.54)],cloth).parent=hull
    st.ball((.77,0,1.66),.156,cloth,hull)
    for name,rings,m in [('Cape',[(.38,.31),(.26,1.35),(.11,1.53),(.02,1.59)],cloth),('Hat',[(.37,1.69),(.013,1.88)],wood)]:
        grid(name,[[(.78+r*cos(i*pi/10),r*sin(i*pi/10),z) for i in range(21)] for r,z in rings],m).parent=hull
    st.wire([(.9,0,1.32),(1.2,-.22,1.1),(1.5,-.27,1.27)],.078,cloth,hull)
    st.wire([(.68,-.32,-.13),(2.14,-.27,2.38)],.028,wood,hull)
    st.wire([(2.36,0,.32),(2.36,0,1.5),(2.85,0,1.5),(2.85,0,1.36)],.029,wood,hull)
    st.drum((2.85,0,1.15),.138,.32,lamp,hull)
    st.ball((2.85,-.09,1.16),.097,flame,hull)
    light=st.light((2.85,-.23,1.15),61,'ff8c35',.19,point=True)
    light.parent=hull


def reeds():
    st.group('05 • Near bank')
    stem=st.mat('Reed stem','604527')
    tip=st.mat('Seed heads','d0b985')
    for side in [-1,1]:
        for clump in range(4):
            y=1.1+clump*.92
            root=st.obj('Wind')
            root.location=(side*y*rng.uniform(.44,.62),y,0)
            for f in range(1,302,9):
                st.key(root,f,rotation_euler=(0,.06*sin(f*.053+clump)+.018*cos(.14*f),0))
            for i in range(12):
                x=rng.uniform(-.24,.24)
                depth=rng.uniform(-.18,.18)
                length=rng.uniform(.35,1.44)
                lean=rng.uniform(-.48,.46)
                def point(t):
                    return Vector((x+lean*t*t,depth,length*t-.05))
                st.wire([point(j/10) for j in range(11)],.004,stem,root)
                for j in range(3):
                    base=point(rng.uniform(.2,.7))
                    outward=rng.uniform(-.48,.48)
                    blade=[]
                    for k in range(11):
                        t=k/10
                        p=base+Vector((outward*t,t*.065,.24*t+.12*sin(t*pi)))
                        w=Vector((.003,.009,.012))*sin(pi*t)**.7
                        blade.append([p-w,p+w])
                    grid('Blade',blade,stem).parent=root
                if i%2:
                    continue
                for j in range(12):
                    t=.84+j*.013
                    dx=rng.uniform(-.05,.05)
                    st.wire([point(t),point(t+.038)+Vector((dx,0,0)),point(t+.09)+Vector((dx*1.3,0,0))],.0037,tip,root)


def create(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    st.scene=scene
    scene.world=bpy.data.worlds.new('Night')
    scene.world.color=(.01,.023,.05)
    scene.render.engine='CYCLES'
    scene.cycles.device='GPU'
    scene.cycles.samples=64
    scene.cycles.max_bounces=3
    scene.cycles.diffuse_bounces=1
    scene.cycles.use_denoising=False
    scene.cycles.use_adaptive_sampling=False
    scene.render.resolution_x=1920
    scene.render.resolution_y=1080
    scene.render.resolution_percentage=100
    scene.render.fps=30
    scene.frame_end=300
    scene.render.image_settings.color_mode='RGB'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    sky()
    ranges()
    water()
    sampan()
    reeds()
    st.group('06 • Crane')
    data=bpy.data.cameras.new('From reflection to sky')
    data.clip_end=6000
    data.clip_start=.035
    scene.camera=cam=st.obj('River crane',data=data)
    for f in range(1,301):
        # The crane rises through the first eight seconds, then eases through
        # the final two seconds so the water can keep breathing under the hold.
        # Smoothstep over the whole rise leaves the last 60 frames almost still
        # while the wave phase continues to travel across the water.
        t=st.ease((f-8)/292)
        st.key(cam,f,location=(.055*t,-2.3*t,.33+5.25*t),rotation_euler=(pi/2-.186+.205*t,0,-.146*(1-t)))
        st.key(data,f,lens=53-18*t)
    scene.frame_set(300)
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
