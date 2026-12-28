"""matières de base : laque, lumière, verre mince"""
import bpy
MAT={}
def nouveau(n): m=bpy.data.materials.new(n); m.use_nodes=True; MAT[n]=m; return m,m.node_tree
def P(n,col,metal=0.,rug=.4,vernis=0.,spec=.5,em=0.,emcol=None,vr=.03):
    m,nt=nouveau(n); b=nt.nodes['Principled BSDF'].inputs; b['Base Color'].default_value=(*col,1); b['Metallic'].default_value=metal; b['Roughness'].default_value=rug; b['Coat Weight'].default_value=vernis; b['Coat Roughness'].default_value=vr; b['Specular IOR Level'].default_value=spec
    if em: b['Emission Color'].default_value=(*(emcol or col),1); b['Emission Strength'].default_value=em
    m.cycles.emission_sampling='NONE' if not em else 'AUTO'; return m
def emission(n,col,force,echant=True):
    m,nt=nouveau(n); nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=force; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o.inputs[0]); m.cycles.emission_sampling='AUTO' if echant else 'NONE'; return m
def verre(n,teinte,ior=1.55,force=1.0,lueur=0.,col=(.25,.65,1.)):
    """verre mince : transparent teinté + reflet selon l'angle ; « lueur » : liseré bleu en vue rasante (réglable par le nœud LUEUR)"""
    m,nt=nouveau(n); nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    def mt(op,a,b): q=N('ShaderNodeMath'); q.operation=op; [L(v,q.inputs[i]) if hasattr(v,'links') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a,b))]; return q
    t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*teinte,1); g=N('ShaderNodeBsdfGlossy'); g.inputs[0].default_value=(1,1,1,1); g.inputs['Roughness'].default_value=0.
    bf=N('ShaderNodeNewGeometry').outputs['Backfacing']; i=mt('ADD',mt('MULTIPLY',bf,1/ior-ior).outputs[0],ior)       # la face interne garde le même angle : pas de miroir noir
    f=N('ShaderNodeFresnel'); L(i.outputs[0],f.inputs[0]); k=mt('MULTIPLY',f.outputs[0],force); k.use_clamp=True; x=N('ShaderNodeMixShader'); L(k.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(g.outputs[0],x.inputs[2])
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); v=N('ShaderNodeValue'); v.name='LUEUR'; v.outputs[0].default_value=lueur; L(mt('MULTIPLY',mt('ADD',mt('POWER',lw.outputs['Facing'],2.2).outputs[0],.10).outputs[0],v.outputs[0]).outputs[0],e.inputs[1])
    ad=N('ShaderNodeAddShader'); L(x.outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); o=N('ShaderNodeOutputMaterial'); L(ad.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
