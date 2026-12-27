// 高画質版の仕上げ: 物の隙間の影、木々の間から差す光、日の方向の霞
import * as THREE from 'three';
import { Pass, FullScreenQuad } from '../vendor/pp/Pass.js';
const VS = 'varying vec2 uv0;void main(){uv0=uv;gl_Position=vec4(position.xy,0.,1.);}';
const HEAD = 'varying vec2 uv0;uniform sampler2D tD;uniform vec2 pj;uniform float near,far;uniform vec3 sunV;float lz(vec2 u){float z=texture2D(tD,u).r;return near*far/(far-z*(far-near));}vec3 vp(vec2 u){float z=lz(u);return vec3((u*2.-1.)*pj*z,-z);}';
export class ScenePass extends Pass {
  constructor(scene, camera, U) {
    super(); this.needsSwap = false; this.scene = scene; this.camera = camera; this.U = U; this.ao = true; this.speed = 0;
    this.rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }); this.rt.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); this.half = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false });
    const u = this.u = { tD: { value: this.rt.depthTexture }, tC: { value: this.rt.texture }, tA: { value: this.half.texture }, pj: { value: new THREE.Vector2() }, near: { value: .1 }, far: { value: 1 }, sunV: { value: new THREE.Vector3() }, sunC: U.sunCol, res: { value: new THREE.Vector2() }, fd: { value: 0 }, on: { value: 1 }, ray: { value: .1 }, sp: { value: 0 } };
    this.qa = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, depthTest: false, depthWrite: false, fragmentShader: HEAD + `uniform vec2 res;uniform float on;
      void main(){float jit=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));vec2 e=1./res;vec3 p=vp(uv0);float z=-p.z,ao=1.;
        if(z<110.&&on>.5){vec3 l=p-vp(uv0-vec2(e.x,0.)),r=vp(uv0+vec2(e.x,0.))-p,d=p-vp(uv0-vec2(0.,e.y)),t=vp(uv0+vec2(0.,e.y))-p;vec3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(d.z)<abs(t.z)?d:t));
          float R=.45+z*.03,pr=min(R/(z*pj.y*2.),.22),o=0.;for(int i=0;i<12;i++){float a=float(i)*2.39996+jit*6.2832,k=(float(i)+.5+jit*.5)/12.;vec3 q=vp(uv0+vec2(cos(a)*pj.y/pj.x,sin(a))*k*pr)-p;float d2=dot(q,q);o+=max(0.,dot(q,n)-.012*z-.015)/(sqrt(d2)+.02)*smoothstep(R*R*2.2,0.,d2);}ao=clamp(1.-o/12.*2.1,0.,1.);}
        float g=0.;if(sunV.z<-.05){vec2 s=sunV.xy/-sunV.z/pj*.5+.5,st=(s-uv0)/22.;if(length(s-.5)<1.6){vec2 q=uv0+st*jit;float w=1.;for(int i=0;i<22;i++){if(q.x>0.&&q.y>0.&&q.x<1.&&q.y<1.)g+=step(.99999,texture2D(tD,q).r)*w;w*=.965;q+=st;}g/=15.;}}
        gl_FragColor=vec4(ao,g,z,1.);}` }));
    this.qc = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, depthTest: false, depthWrite: false, fragmentShader: HEAD + `uniform sampler2D tC,tA;uniform vec2 res;uniform vec3 sunC;uniform float fd,ray,sp;
      void main(){vec3 c=texture2D(tC,uv0).rgb;if(sp>.01){vec2 q=uv0-vec2(.5,.56);float e=smoothstep(.2,.75,length(q*vec2(1.,1.1)));vec2 st=q*e*sp*.085/8.;float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));for(int i=1;i<8;i++)c+=texture2D(tC,uv0-st*(float(i)-j)).rgb;c/=8.;}float z=lz(uv0);vec2 e=1./res;float a=0.,g=0.,w=1e-4,wg=0.;for(int y=-1;y<=2;y++)for(int x=-1;x<=2;x++){vec3 s=texture2D(tA,uv0+(vec2(x,y)-.5)*e).rgb;float k=1./(1e-3+abs(s.z-z)/z*12.+.04);a+=s.x*k;w+=k;g+=s.y;}a/=w;g/=16.;
        vec3 v=normalize(vec3((uv0*2.-1.)*pj,-1.));float m=max(dot(v,sunV),0.),f=1.-exp(-fd*fd*z*z);if(z<far*.9){c*=mix(vec3(1.),pow(vec3(a),vec3(1.05,1.,.95)),1.-f);c+=sunC*f*(.05*pow(m,5.)+.05*pow(m,24.));}
        c+=sunC*g*ray*pow(m,4.);gl_FragColor=vec4(max(c,0.),1.);}` }));
  }
  setSize(w, h) { this.rt.setSize(w, h); const a = Math.ceil(w / 2), b = Math.ceil(h / 2); this.half.setSize(a, b); this.u.res.value.set(a, b); }
  render(r, wb, rb) {
    const c = this.camera, u = this.u, t = Math.tan(c.fov * Math.PI / 360); u.pj.value.set(t * c.aspect, t); u.near.value = c.near; u.far.value = c.far; u.sunV.value.copy(this.U.sunDir.value).transformDirection(c.matrixWorldInverse); u.fd.value = this.scene.fog.density; u.on.value = +this.ao; u.sp.value = this.speed; u.ray.value = .045 + .05 * this.U.dapple.value;
    r.setRenderTarget(this.rt); r.clear(); r.render(this.scene, c); r.setRenderTarget(this.half); this.qa.render(r); r.setRenderTarget(this.renderToScreen ? null : rb); this.qc.render(r);
  }
}
