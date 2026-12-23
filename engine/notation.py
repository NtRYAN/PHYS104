"""KaTeX serialization for the expression trees used to verify answers."""
import ast,re
GREEK={'μ':r'\mu ','π':r'\pi ','ε':r'\varepsilon ','ρ':r'\rho ','θ':r'\theta ','Φ':r'\Phi ','σ':r'\sigma ','ℓ':r'\ell ','λ':r'\lambda ','α':r'\alpha ','Δ':r'\Delta ','κ':r'\kappa ','Ω':r'\Omega ','φ':r'\varphi ','ω':r'\omega '}
def symbol(s):
    s=s.replace('ᵣₘₛ','_{\\rm rms}').replace('ₘ','_m').replace('ₚ','_p').replace('ₒ','_o').replace('ₛ','_s').replace('c₀','c_0').replace('_eq','_{eq}').replace('ₑ','_e')
    for i,c in enumerate('₀₁₂₃₄₅₆₇₈₉'):s=s.replace(c,'_'+str(i))
    for c,tex in GREEK.items():s=s.replace(c,tex)
    return s
def number(x):
    s=f'{x:.7g}'
    if 'e' in s:
        m,e=s.split('e')
        s=m+r'\times 10^{'+str(int(e))+'}'
    return s
def unit(s):
    if not s:return ''
    if s=='× 10⁻¹⁸ N':return r'\times 10^{-18}\,\mathrm{N}'
    return r'\,\mathrm{'+s.replace('μ',r'\mu ').replace('Ω',r'\Omega ').replace('²','^2').replace('³','^3').replace('·',r'\cdot ').replace('°',r'{}^\circ ').replace('⁻¹','^{-1}')+'}'
def tex(n,env,numeric=False):
    def part(x):return tex(x,env,numeric)
    if isinstance(n,ast.Name):
        val=env[n.id]
        if not numeric:return symbol(val)
        s=number(val)
        return '('+s+')' if val<0 or 'times' in s else s
    if isinstance(n,ast.Constant):return str(n.value)
    if isinstance(n,ast.UnaryOp):return '-'+part(n.operand)
    if isinstance(n,ast.Call):
        s=part(n.args[0])
        return {'abs':r'\left|'+s+r'\right|','sqrt':r'\sqrt{'+s+'}','cos':r'\cos('+s+(r'^\circ' if numeric else '')+')'}[n.func.id]
    l,r=part(n.left),part(n.right)
    if isinstance(n.op,ast.Div):return r'\frac{'+l+'}{'+r+'}'
    if isinstance(n.op,ast.Pow):return '{'+l+'}^{'+r+'}'
    if isinstance(n.op,ast.Mult):return l+(r' \times ' if numeric else r'\,')+r
    return '('+l+('+' if isinstance(n.op,ast.Add) else '-')+r+')'

OUTPUT={'E':'E','r':'r','Q':'Q','F':'F','separation':'r','speed':'v','acceleration':'a','resultant':'E_{net}','flux':'Φ','area':'A','enclosed':'Q_{in}','netFlux':'Φ','field':'E','density':'λ','sheetField':'E','potential':'V','charge':'q','pairEnergy':'U','netPotential':'V_P','deltaV':'ΔV','distance':'d','energy':'U','V':'V','capacitance':'C','gap':'d','time':'t','resistance':'R','voltage':'V','length':'ℓ','hotResistance':'R','watts':'P','terminal':'V','internal':'r','current':'I','missing':'I_3','drop':'V_2','force':'F','B':'B','radius':'r','wireLength':'ℓ','circulation':r'\oint B\,ds','forcePerLength':'F/ℓ','turns':'N','coilField':'B','emf':'ε','I':'I','power':'P','L':'L','slope':r'\frac{dI}{dt}','inductance':'L','effective':'V_{rms}','peak':'V_m','XL':'X_L','XC':'X_C','Z':'Z','frequency':'f_0'}
def names(ch,k,t):
    if k=='network':
        x='C' if ch==25 else 'R'
        return [x+'_{12}',x+'_{eq}']
    final={'work':'ΔU','density':'u' if t=='density' else 'B','straight':'B' if t=='field' else 'r','moving':'ε' if t=='voltage' else 'v'}.get(k,OUTPUT.get(t,t))
    prefix={'motion':['a' if t=='speed' else 'F'],'superposition':['E_1'],'gauss':['Q_{in}'],'sphere':['r'],'sum':['Q_{net}'],'thermal':['ΔT'],'divider':['I'],'load':['R_{eq}'],'cell':['ΔV'],'ampere':['I_{in}'],'current':['ε'],'drag':['ε','I'],'dissipation':['ε'],'self':[r'\frac{ΔI}{Δt}'],'loop':['ε'],'inductive':['ω'],'capacitive':['ω'],'impedance':['X'],'power':['Z','I_{rms}'],'resonance':[r'\sqrt{LC}']}
    return prefix.get(k,[])+[final]

