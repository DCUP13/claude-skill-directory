"""Three-layer OpenGL renderer for shoulder anatomy."""

from functools import lru_cache

import moderngl as gl
import numpy as np
from scipy.ndimage import gaussian_filter

from .muscle import Sheet
from .rig import ASSETS

vs2 = """#version 330
in vec3 p;in vec3 n;in vec3 rest0;in float group,ao;
out vec3 eye,nn,rest;flat out float id0;out float factor;
uniform vec4 view;uniform vec3 center;
void main(){
 float a=view.x,b=view.y;
 mat3 R=mat3(1,0,0,0,cos(b),-sin(b),0,sin(b),cos(b))*mat3(-cos(a),0,sin(a),0,1,0,-sin(a),0,-cos(a));
 eye=R*(p-center);
 nn=R*n;rest=rest0;factor=ao;id0=group;
 gl_Position=vec4(eye.x*2./view.z,eye.y*2./view.w,-eye.z/2.,1.);
}"""


def base_program():
    h = (
        (ASSETS / "back_lens.frag")
        .read_text()
        .replace(
            "in float id,factor;", "flat in float id0;in float factor;\n#define id id0"
        )
        .replace(
            "out vec4 result;",
            "layout(location=0) out vec4 result;layout(location=1) out vec4 aux;",
        )
    )
    h = h.replace(
        "float litCap=cap*highlight,litT=Tr*trap;",
        "float litCap=.08*cap*highlight,litT=.03*Tr*trap;",
    )
    h = h.replace(
        "shoulderEdge*.92+trapEdge*.72", "shoulderEdge*.2+trapEdge*.28"
    ).replace("+.42*cap*rearPart", "+.15*cap*rearPart")
    h = h.replace(
        "float lig=sat(trapCord+.41*tendonD*cap+.43*band*Tr+.15*gl(x,.019))",
        "float lig=sat(.47*trapCord+.22*tendonD*cap+.045*band*Tr+.12*gl(x,.019))",
    )
    h = h.replace("vec3(.36,.34,.31)", "vec3(.307,.296,.292)").replace(
        ".000326*fibers", ".000115*fibers"
    )
    h = h.replace("meat*=1.+.25*fibers", "meat*=1.+.168*fibers").replace(
        "vec3(.61,.245,.101)", "vec3(.426,.201,.135)"
    )
    h = h.replace("vec3(.46,.19,.092)", "vec3(.385,.191,.127)").replace(
        "1.-smoothstep(.122,.14,y)", "1.-smoothstep(.129,.134,y)"
    )
    h = h.replace("if(id<100.){", "aux=vec4(n*.5+.5,0.);if(id<100.){").replace(
        "bone=mix(bone", "aux.a=isBlade;bone=mix(bone"
    )
    h = h.replace(
        "if(n.z<0.)n=-n;",
        "if(id<100. && n.z<0.)n=-n; if(id>=100.)n=normalize(vec3(n.xy,abs(n.z)));",
    )
    return h


@lru_cache(None)
def weave():
    rng = np.random.default_rng(6065)
    shape = (512, 2048)

    def plane(a, b):
        q = gaussian_filter(rng.normal(size=shape).astype("f"), (a, b), mode="wrap")
        return (q / q.std() * 0.164 + 0.50).clip(0.0, 1.0)

    return np.uint8(
        np.stack(
            [plane(36, 1.11), plane(71, 2.754), plane(46, 5.78), plane(4, 0.57)],
            axis=-1,
        )
        * 255
    )


class Tissue:
    def __init__(self, rig, w, h, backend=None):
        self.rig = rig
        self.w, self.h = w, h
        try:
            ctx = self.ctx = gl.create_standalone_context(
                require=330, **({"backend": backend} if backend else {})
            )
        except Exception as error:
            raise RuntimeError(
                "OpenGL 3.3 context unavailable. Check the graphics driver or try --backend egl."
            ) from error
        print("GL:", ctx.info["GL_RENDERER"], flush=True)
        vpost = "#version 330\n" + (ASSETS / "post.vert").read_text()
        self.final = ctx.program(
            vertex_shader=vpost,
            fragment_shader=(ASSETS / "tissuepost.frag").read_text(),
        )
        self.quad = ctx.vertex_array(self.final, [])
        self.out = ctx.simple_framebuffer((w, h), components=3)
        self.tex = []
        self.frame = []
        for j, prefix in enumerate(["base", "mus", "bone"]):
            tx = [
                ctx.texture((w, h), 4),
                ctx.texture((w, h), 4),
                ctx.depth_texture((w, h)),
            ]
            tx[-1].compare_func = ""
            for i, x in enumerate(tx):
                x.repeat_x = False
                x.repeat_y = False
                x.filter = (
                    (gl.LINEAR, gl.LINEAR) if i == 0 else (gl.NEAREST, gl.NEAREST)
                )
                self.final[prefix + "CNZ"[i]].value = 3 * j + i
            self.tex += tx
            self.frame.append(ctx.framebuffer(tx[:2], tx[-1]))
        self.shell = ctx.program(vertex_shader=vs2, fragment_shader=base_program())
        self.mus = ctx.program(
            vertex_shader=vs2, fragment_shader=(ASSETS / "fascicle.frag").read_text()
        )
        self.pattern = ctx.texture((2048, 512), 4, weave().tobytes())
        self.pattern.build_mipmaps()
        self.pattern.anisotropy = 4
        self.mus["yarn"].value = 10
        self.tissues = [Sheet(rig, sign, typ) for typ in (2, 1) for sign in (1, -1)]
        first = rig.body_at(0)
        for o in self.tissues:
            o.frame(0, first)
        self.gpu = []

        def model(num, faces, p):
            buf = ctx.buffer(reserve=44 * num)
            vao = ctx.vertex_array(
                p,
                [(buf, "3f 3f 3f 1f 1f", "p", "n", "rest0", "group", "ao")],
                ctx.buffer(faces.astype("I").tobytes()),
            )
            self.gpu.append((buf, vao))

        model(len(rig.vertices), rig.faces, self.shell)
        model(len(rig.mesh["bones"]), rig.mesh["bone_faces"], self.shell)
        for o in self.tissues:
            model(o.n * o.m, o.fs, self.mus)

    def draw(self, k, ang, pitch, width, cx, cy, highlight, trap, glass):
        ctx = self.ctx
        w = self.w
        h = self.h
        for shader in [self.shell, self.mus]:
            shader["view"].value = (ang, pitch, width, width * h / w)
            shader["center"].value = (cx, cy, -0.087)
            for label, val in zip(
                ["highlight", "trap", "glass"], [highlight, trap, glass]
            ):
                if label in shader:
                    shader[label].value = float(val)
        for j in range(3):
            self.frame[j].use()
            self.frame[j].clear(0, 0, 0, 0, depth=1.0)

        def layer(i, v):
            self.gpu[i][0].write(np.ascontiguousarray(v, "f").tobytes())
            self.gpu[i][1].render()

        ctx.enable(gl.DEPTH_TEST)
        self.frame[0].use()
        bod = self.rig.body_at(k)
        layer(0, bod)
        self.frame[2].use()
        layer(1, self.rig.bones_at(k))
        self.frame[1].use()
        self.pattern.use(10)
        for j, o in enumerate(self.tissues):
            layer(2 + j, o.frame(k, bod))
        ctx.disable(gl.DEPTH_TEST)
        self.out.use()
        self.final["size"].value = width * 1000, width * 1000 * h / w
        self.final["glass"].value = glass
        for i, tx in enumerate(self.tex):
            tx.use(i)
        self.quad.render(vertices=3)
        return (
            np.frombuffer(self.out.read(components=3, alignment=1), "B")
            .reshape(h, w, 3)[::-1, :, ::-1]
            .copy()
        )

    def close(self):
        self.ctx.release()
