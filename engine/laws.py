from math import pi, sqrt, cos, radians
eps=8.85e-12
mu=4*pi*1e-7
def build(c,k,t,g,rng,emit,labels):
    pick=rng.choice
    a,b,d=rng.sample(range(2,18),3)
    h=pick([2,3,4,5])
    v=g.split('-',1)[1]
    def num(stem,unit,law,x,*mistakes):
        return emit(stem,unit,law,[x,*mistakes])
    def inverse(stem,unit,law,x,scale=1000):
        return num(stem,unit,law,x,x*scale,x/scale,1/x)
    def concept(stem,law,right,*others):
        return emit(stem,'',law,[right,*others])
    def ratio(stem,law,x):
        return num(stem,'',law,x,*[z for z in (1,h,1/h,h*h,1/h**2,h**3,1/h**3) if z!=x])
    if c==23:
        if k=='flux':
            angle=pick([30,60] if v=='a' else [120,150])
            labels.append(angle)
            f=a*100*b*.01*cos(radians(angle))
            stem=f'E = {a*100} N/C makes {angle}° with the surface normal. '
            if t=='area':return num(stem+f'Signed flux = {f:.6g} N·m²/C. Area?','cm²','A = Φ/(E cos θ)',100*b,b*.01,100*b*cos(radians(angle)),100*b*abs(cos(radians(angle)))**2)
            return num(stem+f'A = {b*100} cm². Signed flux?','N·m²/C','Φ = EA cos θ',f,-f,a*b,f*1e4)
        if k=='gauss':
            labels.extend(['+q₁','−q₂','+q₃'])
            f=(a-b)*1e-9/eps
            if t=='enclosed':return num(f'Net outward flux is {f:.6g} N·m²/C. A +{d} nC charge lies outside. Net enclosed charge?','nC','Q = ε₀Φ',a-b,b-a,a-b+d,(a-b)*1e-9)
            return num(f'A closed surface encloses +{a} and −{b} nC. Another +{d} nC is outside. Net outward flux?','N·m²/C','Φ = Σqᵢₙ/ε₀',f,-f,(a+b)*1e-9/eps,(a-b+d)*1e-9/eps)
        if k=='outside':
            if v=='b':
                labels.extend(['+Q','',''])
                return ratio(f'A Gaussian sphere encloses a single +{a} nC point charge. Its radius increases by {(h-1)*100}%. Find Φ′/Φ.','Φ = Qᵢₙ/ε₀',1)
            labels.extend(['+Q','','+q'])
            return ratio(f'A closed surface contains +{a} nC. An external charge increases by a factor of {h}. Find Φ′/Φ.','Φ = Qᵢₙ/ε₀',1)
        if k=='sphere':
            labels.append(h)
            R=.02*a
            x=9*b/(R**2*h)
            return num(f'A uniformly charged insulating solid sphere of radius {2*a} cm carries {b} nC. Find E at r = R/{h}. Use k = 9 × 10⁹ SI.','N/C','E = kQr/R³',x,x*h**3,x*h,0)
        if k=='line':
            e=a*1e-9/(2*pi*eps*b*.01)
            return num(f'At {b} cm from an infinite positive line, E = {e:.6g} N/C. Linear charge density?','nC/m','λ = 2πε₀rE',a,a/2,a*100,a*b*.01)
        return num(f'An infinite nonconducting sheet carries +{a} nC/m². Field magnitude at {b} cm?','N/C','E = σ/(2ε₀)',a*1e-9/(2*eps),a*1e-9/eps,a*1e-9/(2*eps*b*.01),0)
    if c==24:
        sign=pick([-1,1])
        labels.append('+' if sign>0 else '−')
        if k=='voltage':
            x=900*a*sign/b
            if t=='charge':return num(f'V = {x:.6g} V at {b} cm from a charge. Find q (k = 9 × 10⁹ SI, V∞ = 0).','nC','q = Vr/k',sign*a,-sign*a,sign*a*100,sign*a*b*.01)
            return num(f'A charge of {sign*a} nC is {b} cm from P. Find V(P) relative to infinity. Use k = 9 × 10⁹ SI.','V','V = kq/r',x,-x,x*100/b,x/100)
        if k=='pair':
            labels.append('+')
            x=sign*.9*a*b/d
            return num(f'Charges {sign*a} nC and +{b} nC are {d} cm apart. Interaction energy relative to infinity? Use k = 9 × 10⁹ SI.','μJ','U = kq₁q₂/r',x,-x,x*100/d,x/100)
        if k=='sum':
            n={'line':2,'triangle':3,'square':4}[v]
            labels[:]=['+']*(n-1)+['−']
            x=900*a/b
            return num(f'Each charge is {b} cm from P and has magnitude {a} nC. Use the signs shown and k = 9 × 10⁹ SI. Find V(P), with V∞ = 0.','V','V = Σkqᵢ/r',(n-2)*x,n*x,-n*x,n*x*100/b)
        if k=='uniform':
            if t=='distance':return inverse(f'Potential falls by {a*b} V along a uniform field of {100*a} V/m. Distance traveled?','cm','d = |ΔV|/E',b,100)
            return num(f'Move {b} cm along E = {100*a} V/m. Find Vfinal − Vinitial.','V','ΔV = −Ed',-a*b,a*b,-100*a*b,0)
        if k=='work':return num(f'A {sign*a} μC charge moves through ΔV = −{b} V. Change in electric potential energy?','μJ','ΔU = qΔV',-sign*a*b,sign*a*b,-sign*a*b*1e-6,0)
        labels.append(h)
        return concept(f'Inside a conducting sphere at electrostatic equilibrium, compare V at r = R/{h} to its surface value +{a} V.','E = 0 inside, ΔV = 0','Equal','Greater','Smaller','Opposite signs')
    if k=='network':
        cap=c==25
        unit='μF' if cap else 'Ω'
        symbol='C' if cap else 'R'
        x=a*b/(a+b)
        law='1/Cₛ = Σ1/Cᵢ, Cₚ = ΣCᵢ' if cap else 'Rₛ = ΣRᵢ, 1/Rₚ = Σ1/Rᵢ'
        stem=f'{symbol}₁ = {a} {unit}, {symbol}₂ = {b} {unit}. '
        if v=='mixed':
            stem+=f'{symbol}₃ = {d} {unit}. '
            z=(a+b)*d/(a+b+d) if cap else d+x
            return num(stem+'Equivalent value between the open terminals? ',unit,law,z,a+b+d,x,a+b,1/(1/a+1/b+1/d))
        return num(stem+'Find the equivalent value shown.',unit,law,x if (v=='series')==cap else a+b,a+b if (v=='series')==cap else x,1/x,1/(a+b))
    if k in ('sharing','branch'):
        cap=c==25
        symbol='C' if cap else 'R'
        measure='charge magnitude' if cap else 'current magnitude'
        return concept(f'{symbol}₂ = {h}{symbol}₁. A nonzero DC voltage is applied across the terminals. Compare the {measure} of element 1 to element 2 in steady state.','Q = CV, same series charge' if cap else 'I = V/R, same series current',*(['Equal','Greater','Smaller','Both zero'] if v=='series' else ['Smaller' if cap else 'Greater','Equal','Greater' if cap else 'Smaller','Both zero']))
    if c==25:
        if k=='definition':
            if t=='Q':return inverse(f'A {a} μF capacitor is charged to {b} V. Find the charge magnitude on one plate.','μC','Q = CV',a*b,1e6)
            return num(f'Each plate carries charge of magnitude {a*b} μC on a {a} μF capacitor. Voltage?','V','V = Q/C',b,a*a*b,1/b,2*b)
        if k=='plate':
            x=eps*a*.001/(b*.0001)*1e12
            stem=f'Air plates have area {10*a} cm² each. '
            if t=='gap':return num(stem+f'C = {x:.6g} pF. Separation?','mm','d = ε₀A/C',b/10,b/1e4,b*1000,b/5)
            return num(stem+f'The gap is {b/10} mm. Capacitance?','pF','C = ε₀A/d',x,2*x,x*1e4,x/1000)
        if k=='stored':return num(f'A {a} μF capacitor is connected to {b} V. Stored energy?','μJ','U = CV²/2',a*b*b/2,a*b*b,a*b/2,a*b*b/2e6)
        fixed=v=='a'
        return ratio(f'A charged air capacitor is {"kept connected to its ideal battery" if fixed else "disconnected and isolated"}. A dielectric κ = {h} fills the gap. Find U′/U.','U = CV²/2' if fixed else 'U = Q²/(2C)',h if fixed else 1/h)
    if c==26:
        if k=='transport':
            if t=='Q':return inverse(f'{a} mA flows for {b} s. How much charge passes?','mC','Q = It',a*b)
            return inverse(f'{a*b} mC crosses a section at {a} mA. Elapsed time?','s','t = Q/I',b)
        if k=='drift':
            x=a/(8.5e28*1.6e-19*b*1e-6)*1000
            return num(f'A wire of area {b} mm² carries {a} A. For n = 8.5 × 10²⁸ m⁻³ and e = 1.6 × 10⁻¹⁹ C, find drift speed.','mm/s','v = I/(neA)',x,x/1000,x/1e6,x*b)
        if k=='ohm':
            if t=='voltage':return inverse(f'A {a} kΩ resistor carries {b} mA. Find the voltage drop.','V','V = IR',a*b)
            return inverse(f'A {a*b} V drop drives {b} mA through an ohmic resistor. Find R.','kΩ','R = V/I',a)
        if k=='thermal':
            x=a*(1+.004*5*b)
            return num(f'R at 20°C is {a} Ω. At {20+5*b}°C with α = 0.004 °C⁻¹, find R.','Ω','R = R₀(1 + αΔT)',x,x-a,x+.08*a,2*a-x)
        if k=='material':return num(f'A wire has ρ = 1.7 × 10⁻⁸ Ω·m, area {b} mm² and resistance {17*a} mΩ. Length?','m','ℓ = RA/ρ',a*b,a*b*1000,a*b*1e6,a/b)
        if k=='stretch':return ratio(f'Wire length increases by {(h-1)*100}% at constant volume and resistivity. Find R′/R.','Aℓ constant, R = ρℓ/A',h*h)
        return num(f'A {a} Ω resistor is held at {b} V. Find the dissipated power.','W','P = V²/R',b*b/a,a*b,b/a,a*a/b)
    if c==27:
        if k=='node':return num(f'I₁ = {a+b} mA enters a junction. I₂ = {b} mA leaves. Find the other outgoing current.','mA','ΣIᵢₙ = ΣIₒᵤₜ',a,a+2*b,-a,b)
        if k=='divider':return num(f'Series resistors R₁ = {a} Ω and R₂ = {b} Ω share {d} V. Voltage across R₂?','V','V₂ = V R₂/(R₁+R₂)',d*b/(a+b),d*a/(a+b),d,d*b/a)
        if k=='load':return num(f'A {d} V source has internal resistance {a/10} Ω and load {b} Ω. Loop current?','A','I = ε/(R + r)',d/(b+a/10),d/b,d/(b-a/10),d*10/a)
        if t=='terminal':return num(f'A battery of emf {a+5} V supplies {b/10} A. Internal resistance {d/10} Ω. Terminal voltage?','V','V = ε − Ir',a+5-b*d/100,a+5+b*d/100,a+5,b*d/100)
        return num(f'A discharging battery of emf {a+5} V supplies {b} A at {a+5-b/10:.1f} V. Find internal resistance.','Ω','r = (ε − V)/I',.1,-.1,b/10,(a+5)/b)
    if c==28:
        positive=pick([True,False])
        labels.append('+' if positive else '−')
        charge='proton' if positive else 'electron'
        if k=='hand':
            up=((v.startswith('east')==v.endswith('in'))==positive)
            return concept(f'A {charge} moves at {a} km/s as drawn. The field is {b} mT (× into page, • out). Direction of magnetic force?','F = q v × B','Up' if up else 'Down','Down' if up else 'Up','Along v','Zero')
        if k=='lorentz':
            x=1.6*a*b*.1
            if t=='B':return num(f'A {charge} moving perpendicular to B at {a} km/s feels {x:.5g} × 10⁻¹⁸ N. Use |q| = 1.6 × 10⁻¹⁹ C. Field magnitude?','mT','B = F/(|q|v)',b,b/1000,b*1000,b*a)
            return num(f'A {charge} crosses {b} mT perpendicularly at {a} km/s. Use |q| = 1.6 × 10⁻¹⁹ C. Force magnitude?','× 10⁻¹⁸ N','F = |q|vB',x,x/1000,x*1000,0)
        if k=='selector':
            return num(f'A {charge} passes undeflected through mutually perpendicular E = {a*100} V/m and B = {b} mT, both normal to v. Speed?','km/s','v = E/B',100*a/b,100*a*b,b/(100*a),1e5*a/b)
        if k=='orbit':
            x=1.67e-27*a*1e4/(1.6e-19*b*.001)*100
            return num(f'A proton enters {b} mT perpendicularly at {a*10} km/s. Use m = 1.67 × 10⁻²⁷ kg and q = 1.6 × 10⁻¹⁹ C. Orbit radius?','cm','r = mv/(|q|B)',x,2*x,x/100,x/1000)
        if k=='bend':return ratio(f'For the same ion moving perpendicular to B, speed increases by 100% and B becomes {h} times its initial value. Find r′/r.','r ∝ v/B',2/h)
        return num(f'A straight conductor carrying {a} A in a perpendicular {b/10} T field feels {a*b*d/1000:g} N. Active length?','cm','ℓ = F/(IB)',d,d/100,100*d,a*d)
    if c==29:
        if k=='straight':
            x=20*a/b
            if t=='distance':return num(f'A long straight wire carries {a} A. At what distance is B = {x:.6g} μT?','cm','r = μ₀I/(2πB)',b,2*b,b/100,b*100)
            return num(f'A long straight wire carries {a} A. Find B at {b} cm.','μT','B = μ₀I/(2πr)',x,x/100,2*x,x*100/b)
        if k=='ampere':
            labels.extend(['⊙','⊗','⊙'])
            return num(f'An anticlockwise Amperian loop encloses {a} A out and {b} A into the page. Another {d} A is outside. Find ∮B·ds.','μT·m','∮B·ds = μ₀Iₑₙc',mu*1e6*(a-b),mu*1e6*(b-a),mu*1e6*(a+b),mu*1e6*(a-b+d))
        stem=f'Long parallel wires carry {a} A and {b} A, {d} cm apart, as shown. '
        if k=='attract':
            same=v=='same'
            return concept(stem+'How do they interact?','Parallel currents attract and antiparallel currents repel.','Attract' if same else 'Repel','Repel' if same else 'Attract','No force','Only one feels a force')
        if k=='parallel':
            x=20*a*b/d
            return num(stem+'Magnitude of force per unit length?','μN/m','F/ℓ = μ₀I₁I₂/(2πd)',x,2*x,x/100,x*d)
        if k=='magflux':
            if v=='b':
                return num(f'Flux through one part of a closed surface is +{b} μWb. What is the signed flux through the remaining surface?','μWb','ΣΦ = 0',-b,b,0,2*b)
            labels.extend(['B','',''])
            return num(f'A closed surface in a {a} mT field has outward flux {b} μWb through one patch. Signed net flux over the entire surface?','μWb','∮B·dA = 0',0,b,-b,2*b)
        x=mu*a*100*b/.5*1000
        stem=f'A long 50 cm air solenoid carries {b} A. '
        if t=='turns':return num(stem+f'B = {x:.6g} mT. Number of turns?','','N = Bℓ/(μ₀I)',100*a,200*a,a*10000,a*1e5)
        return num(stem+f'Find B for {a*100} turns.','mT','B = μ₀NI/ℓ',x,2*x,x/100,x/1000)
    if c==30:
        if k=='steady':
            if v=='out':
                return ratio(f'A {a*10}-turn coil experiences a linear flux increase. The same flux change now takes {h} times as long. Find the new emf magnitude divided by the original.','|ε| = N|ΔΦ|/Δt',1/h)
            return concept(f'A fixed {a*10}-turn coil sits in a constant uniform perpendicular field of {b} mT. What happens to the induced emf when the coil is left stationary?','ΔΦ = 0','Remains zero','Increases','Decreases from a nonzero value','Alternates sign')
        if k=='faraday':
            x=a*10*b/d
            stem=f'Flux per turn increases uniformly by {b} mWb in {d} ms. '
            if t=='turns':return num(stem+f'Induced emf magnitude = {x:.6g} V. Turn count?','','N = |ε|Δt/|ΔΦ|',10*a,a*10/d,10*a*d,a*1e4)
            return num(stem+f'Emf magnitude for {a*10} turns?','V','|ε| = N|ΔΦ|/Δt',x,x/(10*a),x*.001,x*1000)
        B=a/10
        length=b/100
        emf=B*length*d
        stem=f'A {b} cm rod slides on ideal rails perpendicular to B = {B} T and to its own length. '
        if t=='speed':return inverse(stem+f'Motional emf is {emf*1000:g} mV. Speed?','m/s','v = ε/(Bℓ)',d)
        stem+=f'Speed = {d} m/s. '
        if k=='moving':return num(stem+'Motional emf magnitude?','mV','ε = Bℓv',emf*1000,emf,emf*1e5,0)
        stem+=f'Total resistance = {h} Ω. '
        if k=='current':return num(stem+'Induced current magnitude?','mA','I = Bℓv/R',emf*1000/h,emf*1000*h,emf*1000,emf/h)
        if k=='drag':
            x=B*length*emf/h*1000
            return num(stem+'What force magnitude maintains constant speed without friction?','mN','F = BIℓ = B²ℓ²v/R',x,x*h,x/1000,x*1e4)
        x=emf**2/h*1000
        return num(stem+'Joule heating power?','mW','P = (Bℓv)²/R',x,x*h*h,x/1000,x*1e4)
    if c!=32:raise ValueError(c)
    f=10*a
    if k=='rms':
        x=b*10
        if t=='peak':return num(f'A {f} Hz sinusoidal source reads {x} V rms. Peak voltage?','V','Vₘ = √2 Vᵣₘₛ',x*sqrt(2),x/sqrt(2),2*x,x)
        return num(f'A {f} Hz sine wave peaks at {x} V. RMS voltage?','V','Vᵣₘₛ = Vₘ/√2',x/sqrt(2),x*sqrt(2),x/2,x)
    if k in ('inductive','capacitive'):
        ind=k=='inductive'
        value=b*10
        unit='mH' if ind else 'μF'
        law='X_L = 2πfL' if ind else 'X_C = 1/(2πfC)'
        x=2*pi*f*value*.001 if ind else 1e6/(2*pi*f*value)
        stem=f'At {f} Hz, '
        if t in ('L','capacitance'):
            return num(stem+f'the reactance magnitude is {x:.6g} Ω. Find the component value.',unit,law,value,value*2*pi,value/(2*pi),value*(.001 if ind else 1e-6))
        return num(stem+f'find the reactance magnitude of {value} {unit}.','Ω',law,x,x/(2*pi) if ind else x*2*pi,1/x,x*1000 if ind else x*1e-6)
    if k=='resonance':
        x=1/(2*pi*sqrt(a*.01*b*1e-5))
        return num(f'Series RLC with L = {10*a} mH and C = {10*b} μF. Resonant frequency?','Hz','f₀ = 1/(2π√LC)',x,x*2*pi,x/1000,x/sqrt(1000))
    if k=='phase' and pick([True,False]):b=d
    stem=f'Series RLC with R = {a} Ω, X_L = {b} Ω and X_C = {d} Ω. '
    z=sqrt(a*a+(b-d)**2)
    if k=='phase':
        options=['Current leads','Current lags','In phase','No current']
        right=options.pop(0 if b<d else 1 if b>d else 2)
        return concept(stem+'Current relative to source voltage?','tan φ = (X_L − X_C)/R',right,*options)
    if k=='impedance':return num(stem+'Impedance magnitude?','Ω','Z = √(R² + (X_L − X_C)²)',z,sqrt(a*a+(b+d)**2),a,abs(b-d))
    return num(stem+f'Source = {h*10} V rms. Average power?','W','P = Vᵣₘₛ² R/Z²',(h*10)**2*a/z**2,(h*10)**2/z,(h*10)**2/a,(h*10)**2*a/(2*z**2))


