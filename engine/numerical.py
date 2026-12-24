"""Numerical pool: approved original models plus linked two-law problems."""
from math import sqrt
from conceptual import card,table,line,label,arrow
import chapters
EXCLUDE={'scale','direction','outside','metal','dielectric','sharing','stretch','branch','hand','bend','attract','magflux','steady','opposition','phase'}
# input symbols and SI values are chosen backwards for clean intermediate quantities
def chain(c,r,reverse):
    a,b,d=r.sample([2,3,4,5,6,8],3)
    def finish(pages,topic,stem,given,converted,law,why,steps,answer,unit,intermediate,art=None):
        fmt=lambda x:f'{x:.4g} {unit}'.strip()
        errors=[(intermediate,'هذا ناتج الخطوة الأولى قبل تطبيق القانون الثاني.'),(answer*1000,'يوجد عامل ألف زائد في تحويل الوحدات.'),(answer/1000,'ينقص الناتج عامل ألف في تحويل الوحدات.'),(answer*2,'تضاعف الناتج. راجع معامل القانون الثاني.'),(answer/2,'أُضيف عامل نصف غير مطلوب.')]
        if topic=='angle':
            import math
            errors=[(intermediate,'عُكست إشارة التدفق. الإشارة السالبة تعني زاوية منفرجة.'),(math.radians(answer),'هذا القياس بالراديان والمطلوب بالدرجات.'),(math.cos(math.radians(answer)),'هذه قيمة جيب التمام، بقي أخذ الدالة العكسية.')]
        if topic=='acHeat':
            errors[0]=(intermediate,'استُخدم جهد القمة مباشرة بدل الجهد الفعّال.')
        bad={fmt(z):msg for z,msg in errors if fmt(z)!=fmt(answer)}
        q=card(r,c,'linked',topic,pages,stem,law,given,why,steps,art or table([('01',given[0]),('02',given[1]),('03',given[2])]),fmt(answer),list(bad.items())[:3],topic+'-'+str(a))
        q['category']='numerical'
        q['solutionSteps']['conversions']=converted
        return q
    if c in (22,24):
        E=900*a
        q=a*b*b
        if c==22:
            x=E*d/1000
            return finish('8–13, 28–33','probeForce',f'A +{q} nC point source is {b*10} cm from a +{d} μC probe. First find the source field, then the force magnitude in mN. Use k = 9 × 10⁹ SI.',[f'Q={q} nC',f'r={10*b} cm',f'q={d} μC'],[f'r={b/10} m',f'Q={q} × 10⁻⁹ C',f'q={d} × 10⁻⁶ C'],'E = kQ/r², F = qE','المجال ناتج عن المصدر فقط. اضربه في شحنة الاختبار.',[f'E = 9 × {q} / {b/10}² = {E} N/C',f'F = {E} × {d} × 10⁻⁶ N = {x:g} mN'],x,'mN',E,chapters.draw(24,'pair','pair-'+r.choice('ab'),['+','+']).split('>',1)[1].split('</svg>')[0])
        v=90*a*b
        return finish('4–10, 20–28','transfer',f'Bring +{d} μC from infinity to a point {10*b} cm from +{q} nC. Find the change in potential energy. Use k = 9 × 10⁹ SI.',[f'Q={q} nC',f'r={10*b} cm',f'q={d} μC'],[f'r={b/10} m',f'Q={q} × 10⁻⁹ C',f'q={d} × 10⁻⁶ C'],'V = kQ/r, ΔU = qV','احسب جهد المصدر ثم اضربه في الشحنة المنقولة.',[f'V = 9 × {q}/{b/10} = {v} V',f'ΔU = {d} × {v} = {d*v} μJ'],d*v,'μJ',v)
    if c==23 and reverse:
        from math import cos,sin,radians
        angle=r.choice([30,45,60,120,135,150])
        phi=a*b*cos(radians(angle))
        art=line(200,24,200,142)+arrow(200,83,354,83)+label(365,88,'n')+arrow(200,83,200+68*cos(radians(angle)),83-68*sin(radians(angle)))+label(200+85*cos(radians(angle)),88-76*sin(radians(angle)),'E')
        return finish('4–12','angle',f'A flat area of {b*100} cm² has signed flux {phi:.6g} N·m²/C in a uniform {100*a} N/C field. Find the angle in degrees between the field and the indicated normal.',[f'E = {100*a} N/C',f'A = {b*100} cm²',f'Φ = {phi:.6g} N·m²/C'],[f'A = {b/100} m²'],'cosθ = Φ/(EA)','اقسم التدفق الموقّع على حاصل ضرب المجال والمساحة ثم استخدم معكوس جيب التمام بالدرجات.',[f'cos θ = {phi:.6g} / ({100*a} × {b/100}) ≈ {cos(radians(angle)):.5g}',f'θ ≈ {angle}°'],angle,'°',180-angle,art)
    if c==23:
        q=a+b
        area=d*.01
        flux=q*1e-9/8.85e-12
        return finish('4–21','faceField',f'A closed box encloses +{a} nC and +{b} nC. Only one face has nonzero flux. Its area is {d*100} cm² and the field is uniform and normal there. Find its magnitude. ε₀ = 8.85 × 10⁻¹² SI.',[f'q₁={a} nC',f'q₂={b} nC',f'A={d*100} cm²'],[f'Q={q} × 10⁻⁹ C',f'A={area} m²'],'Φ = Q/ε₀, E = Φ/A','كل التدفق المحسوب من الشحنة المحصورة يمر من وجه واحد.',[f'Φ = {q} × 10⁻⁹ / (8.85 × 10⁻¹²) ≈ {flux:.5g}',f'E = {flux:.5g}/{area} ≈ {flux/area:.5g} N/C'],flux/area,'N/C',flux)
    if c in (25,27):
        cap=c==25
        unit='μF' if cap else 'Ω'
        symbol='C' if cap else 'R'
        topology='parallel' if reverse else 'series'
        add=cap==reverse
        eq=a+b if add else a*b/(a+b)
        value=eq*d*d/2 if cap else d*d/eq
        ask='total stored energy in μJ' if cap else 'total power in W'
        art=chapters.draw(c,'network','network-'+topology,[]).split('>',1)[1].split('</svg>')[0]
        return finish('13–29' if cap else '15–30 + 26/26–33','networkEnergy' if cap else 'networkPower',f'{symbol}₁ = {a} {unit} and {symbol}₂ = {b} {unit} in {topology} are connected to {d} V. Find {ask}.',[f'{symbol}₁={a} {unit}',f'{symbol}₂={b} {unit}',f'V={d} V'],['1 μF = 10⁻⁶ F · 1 μJ = 10⁻⁶ J'] if cap else [],'U = CV²/2' if cap else 'P = V²/R','ابدأ بالمكافئ بين الطرفين ثم استخدم جهد المصدر كاملًا.',[f'{symbol}eq = '+(f'{a}+{b}' if add else f'{a}×{b}/({a}+{b})')+f' ≈ {eq:.5g} {unit}',(f'U = {eq:.5g} × {d}²/2' if cap else f'P = {d}²/{eq:.5g}')+f' ≈ {value:.5g}'],value,'μJ' if cap else 'W',eq,art)
    if c==26:
        return finish('6–22','passedCharge',f'A constant {a*b} V is applied to {a} kΩ for {d} s. Find the charge transferred in mC.',[f'V={a*b} V',f'R={a} kΩ',f't={d} s'],[f'R={a*1000} Ω'],'I = V/R, Q = It','التيار يحدد كمية الشحنة العابرة في كل ثانية.',[f'I = {a*b}/{a*1000} A = {b} mA',f'Q = {b} × {d} = {b*d} mC'],b*d,'mC',b)
    if c==28:
        speed=a*1000
        x=1.67e-27*speed/(1.6e-19*d*.001)*100
        return finish('18–32','analyzer',f'A proton passes undeflected through crossed fields E = {a*b} V/m and B = {b} mT. It enters a perpendicular {d} mT analyzer. Find its orbit radius. m = 1.67 × 10⁻²⁷ kg, e = 1.6 × 10⁻¹⁹ C.',[f'E={a*b} V/m',f'B₁={b} mT',f'B₂={d} mT'],['1 mT = 10⁻³ T'],'v = E/B₁, r = mv/(qB₂)','المجال الأول ينتقي السرعة والثاني يحني المسار.',[f'v = {a*b}/{b*.001} = {speed} m/s',f'r = (1.67 × 10⁻²⁷ × {speed}) / (1.6 × 10⁻¹⁹ × {d*.001}) ≈ {x/100:.5g} m = {x:.5g} cm'],x,'cm',speed)
    if c==29:
        B=20*a/d
        return finish('11–20','mutual',f'Two parallel wires carry {a} A and {b} A at separation {d} cm. Find the magnitude of the force on 50 cm of the second wire. μ₀ = 4π × 10⁻⁷ SI.',[f'I₁={a} A',f'I₂={b} A',f'd={d} cm'],[f'd={d/100} m','ℓ=0.5 m'],'B = μ₀I₁/(2πd), F = BI₂ℓ','احسب مجال السلك الأول عند الثاني ثم القوة على الطول المطلوب.',[f'B = 20 × {a}/{d} ≈ {B:.5g} μT',f'F = {B:.5g} × {b} × 0.5 ≈ {B*b/2:.5g} μN'],B*b/2,'μN',B)
    if c in (30,31):
        val=a*b/d
        if c==30:
            return finish('8–18 + 26/12–22','coilCurrent',f'Flux per turn changes by {a} mWb in {d} ms through a {b*10}-turn coil. Total resistance is 10 Ω. Neglect self-induction. Induced current magnitude?',[f'ΔΦ={a} mWb',f'N={b*10}',f'Δt={d} ms','R=10 Ω'],['1 ms = 10⁻³ s','1 mWb = 10⁻³ Wb'],'ε = N|ΔΦ|/Δt, I = ε/R','اضرب معدل تغير التدفق في اللفات ثم اقسم على المقاومة.',[f'|ε| = {b*10} × {a}/{d} ≈ {val*10:.5g} V',f'I = {val*10:.5g}/10 ≈ {val:.5g} A'],val,'A',val*10)
        return finish('10–18','energyRise',f'In {d} ms, current rises uniformly from zero to {b} A in a coil. Its induced emf has magnitude {val:.7g} V. Find the final magnetic energy.',[f'|ε|={val:.7g} V',f'I={b} A',f'Δt={d} ms'],[f'Δt={d/1000} s'],'L = |ε|Δt/ΔI, U = LI²/2','استنتج الحث من تغير التيار ثم استخدم التيار النهائي.',[f'L ≈ {val:.7g} × {d}/{b} = {a} mH',f'U = {a} × {b}²/2 = {a*b*b/2} mJ'],a*b*b/2,'mJ',a)
    return finish('15–25, 54–57','acHeat',f'A sinusoidal source of peak voltage {a*b} V drives a pure {b} Ω resistor. Find average power.',[f'Vm={a*b} V',f'R={b} Ω','AC'],[],'Vrms = Vm/√2, P = Vrms²/R','حوّل جهد القمة إلى الفعّال قبل حساب القدرة.',[f'Vrms = {a*b}/√2 ≈ {a*b/sqrt(2):.5g} V',f'P = {a*b}²/(2 × {b}) = {a*a*b/2} W'],a*a*b/2,'W',a*a*b)

