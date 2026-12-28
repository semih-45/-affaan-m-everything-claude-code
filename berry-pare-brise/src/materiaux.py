"""matériaux de la citadine et des décors"""
import bpy,os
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
def image(n,chemin,force=0.,rug=.35,vernis=.5):
    m,nt=nouveau(n); b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(chemin)); t.extension='EXTEND'; nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rug; b.inputs['Coat Weight'].default_value=vernis
    if force: nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=force
    return m
def materiaux(D):
    P('bleu',(.012,.150,.66),.50,.27,1.); P('noir',(.004,.005,.007),0,.12,1.); P('plastique',(.012,.013,.015),0,.55); P('rainure',(.002,.002,.003),0,.7); P('joint',(.004,.004,.005),0,.45); P('masque',(.003,.004,.006),0,.05,1.); P('grille',(.006,.006,.007),0,.5); P('garniture',(.16,.18,.21),0,.75); P('noirmat',(.003,.003,.004),0,.9)
    P('alu',(.75,.78,.82),1,.18); P('alu_clair',(.86,.89,.93),1,.22); P('jante_noire',(.010,.011,.013),.3,.28,.6); P('pneu',(.010,.010,.011),0,.62); P('disque',(.38,.39,.41),1,.30); P('etrier',(.02,.20,.80),.1,.3,1.); P('cuve',(.02,.022,.028),.9,.12)
    emission('led_av',(.80,.92,1.),9.); emission('led_ar',(1.,.022,.012),6.); emission('led_ar2',(1.,.03,.015),2.2); P('lentille',(.02,.05,.10),0,.02,1.,.9); verre('glace_optique',(.96,.98,1.),1.45)
    verre('verre',(.80,.93,.975),1.62); verre('verre_sombre',(.50,.68,.80),1.62); verre('verre_toit',(.34,.52,.66),1.65); P('serigraphie',(.003,.004,.006),0,.05,1.); P('tranche',(.10,.55,.85),0,.15,1.,.8,.55,(.10,.62,1.)); P('miroir',(.93,.96,.98),1,.015)
    P('cuir',(.62,.66,.70),0,.45,.15); P('cuir_bleu',(.03,.19,.62),0,.5,.1); P('planche',(.075,.088,.11),0,.55); P('volant',(.018,.020,.025),0,.42); P('moquette',(.03,.035,.045),0,.95)
    image('ecran',D+'/assets/ecran.png',2.2); image('plaque',D+'/assets/plaque.png',.25)
    complements()
def complements():
    """matériaux utilisés seulement par les scènes (absents du fichier de la voiture)"""
    verre('verre_eclat',(.88,.955,.985),1.7,1.15,.035); P('tranche_eclat',(.16,.55,.80),0,.1,1.,.8,.55,(.20,.66,1.))
