"""PHYS 104 problem engine. Run "py generator.py --build" after editing a model.
Use "py generator.py --chapter 24 --count 15 --seed 104" for a JSON practice set.
The browser runs the same expression trees and permutation of each parameter grid.
"""
from __future__ import annotations
import argparse
import ast
from dataclasses import dataclass
import json
import math
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
CHAPTERS = {
    22: "المجال الكهربائي", 23: "قانون غاوس", 24: "الجهد الكهربائي",
    25: "السعة والعوازل", 26: "التيار والمقاومة", 27: "دوائر التيار المستمر",
    28: "المجالات المغناطيسية", 29: "مصادر المجال المغناطيسي",
    30: "قانون فاراداي", 31: "الحث", 32: "دوائر التيار المتردد",
}
CONSTANTS = {"pi": math.pi, "eps": 8.85e-12, "mu": 4e-7 * math.pi, "k": 8.99e9}
OPERATIONS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Pow: "^"}


def expression(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.Name) and node.id in {*CONSTANTS, "a", "b", "c", "d"}:
        return node.id
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
        return [OPERATIONS[type(node.op)], expression(node.left), expression(node.right)]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        if node.func.id in ("sqrt", "sin", "cos", "exp") and len(node.args) == 1:
            return [node.func.id, expression(node.args[0])]
    raise ValueError(ast.dump(node))


def solve(tree, values):
    if isinstance(tree, (float, int)):
        return tree
    if isinstance(tree, str):
        return values[tree]
    symbol, *terms = tree
    x = solve(terms[0], values)
    if len(terms) == 1:
        return getattr(math, symbol)(x)
    y = solve(terms[1], values)
    return {"+": float.__add__, "-": float.__sub__, "*": float.__mul__,
            "/": float.__truediv__, "^": float.__pow__}[symbol](float(x), float(y))


@dataclass(frozen=True)
class Model:
    id: str
    chapter: int
    bounds: list
    text: str
    formula: str
    tree: list
    unit: str
    hint: str
    diagram: str
    size: int
    stride: int


models = []


def model(identifier, bounds, statement, formula, computation, unit, hint, diagram):
    ranges = [list(map(int, pair.split(":"))) for pair in bounds.split()]
    size = math.prod(hi - lo + 1 for lo, hi in ranges)
    stride = max(1, round(size * 0.61803398875))
    while math.gcd(size, stride) != 1:
        stride += 1
    tree = expression(ast.parse(computation, mode="eval").body)
    models.append(Model(identifier, int(identifier[:2]), ranges, statement,
                        formula, tree, unit, hint, diagram, size, stride))


model("22-force", "2:80 3:90 11:98", "Two charges of +{a} nC and −{b} nC are {c} cm apart in vacuum. Find the magnitude of the attractive force. Use k = 8.99 × 10⁹ N·m²/C².", r"F=k|q_1q_2|/r^2", "k*a*b/1e18/(c/100)**2", "N", "حوّل الشحنتين من نانوكولوم والمسافة من سنتيمتر قبل تربيعها. الإشارتان تحددان اتجاه القوة.", "dipole")
model("22-field", "2:96 11:92", "What is the electric field magnitude {b} cm from a +{a} nC point charge? Use k = 8.99 × 10⁹ N·m²/C².", r"E=k|q|/r^2", "k*a/1e9/(b/100)**2", "N/C", "قس المسافة من مركز الشحنة. المجال يتناقص مع مربع المسافة.", "radial")
model("22-test", "5:96 20:480", "A +{a} μC test charge experiences a force of {b} mN. Find the field magnitude.", r"E=F/|q|", "b*1000/a", "N/C", "اقسم القوة بالنيوتن على الشحنة بالكولوم. نسبة الملّي إلى الميكرو تساوي ألفًا.", "field")
model("22-acceleration", "3:85 14:450 2:48", "A {c} mg bead with charge +{a} nC is released in a uniform field of {b} kN/C. Neglect gravity. Find its initial acceleration.", r"a=qE/m", "a*b/c", "m/s²", "استعمل قانون نيوتن الثاني. يتلاشى عامل التحويل لأن حاصل ضرب النانو والكيلو يساوي عامل تحويل الملّيغرام إلى كيلوغرام.", "field")
model("22-midpoint", "3:96 11:98", "Two point charges +{a} nC and −{a} nC are separated by {b} cm. Find the electric field magnitude at their midpoint. Use k = 8.99 × 10⁹ N·m²/C².", r"E=2k|q|/(d/2)^2", "2*k*a/1e9/(b/200)**2", "N/C", "عند المنتصف يتجه المجالان نحو الشحنة السالبة. اجمع مقداريهما بعد تنصيف المسافة.", "dipole")
model("22-components", "12:280 12:280", "At a point in space the field components are Eₓ = {a} N/C and Eᵧ = {b} N/C. Find the field magnitude.", r"E=\sqrt{E_x^2+E_y^2}", "sqrt(a**2+b**2)", "N/C", "المركبتان متعامدتان، لذا احسب طول المتجه بنظرية فيثاغورس.", "vector")

model("23-flux", "10:480 2:80 10:80", "A uniform electric field of {a} N/C makes an angle of {c}° with the normal to a flat surface of area {b} cm². Find the electric flux.", r"\Phi_E=EA\cos\theta", "a*b/10000*cos(c*pi/180)", "N·m²/C", "احسب الزاوية من العمودي على السطح. حوّل المساحة إلى متر مربع واضرب في جيب التمام.", "flux")
model("23-charge", "2:97 2:50", "A closed surface contains +{a} nC and +{b} nC. Find the net outward electric flux. Use ε₀ = 8.85 × 10⁻¹² F/m.", r"\Phi_E=(q_1+q_2)/\varepsilon_0", "(a+b)/1e9/eps", "N·m²/C", "اجمع الشحنات المحصورة واقسم مجموعها على سماحية الفراغ.", "gauss")
model("23-inverse", "12:980 2:20", "A closed cylinder has outward fluxes of {a} and {b} N·m²/C through its end caps and zero flux through its side. Find the enclosed charge in nC. Use ε₀ = 8.85 × 10⁻¹² F/m.", r"q=\varepsilon_0(\Phi_1+\Phi_2)", "eps*(a+b)*1e9", "nC", "اجمع الفيض الخارج من السطح المغلق ثم اضرب في سماحية الفراغ وحوّل إلى نانوكولوم.", "gauss")
model("23-sheet", "2:98 11:88", "A very large nonconducting sheet carries +{a} nC uniformly over each {b} m². Find the field magnitude near the sheet. Use ε₀ = 8.85 × 10⁻¹² F/m.", r"E=\sigma/(2\varepsilon_0)", "a/1e9/b/(2*eps)", "N/C", "يتوزع الفيض بالتساوي على وجهي سطح غاوس. احسب كثافة الشحنة أولًا.", "flux")
model("23-line", "2:88 5:95", "An infinitely long wire carries +{a} nC/m. Find the field magnitude at {b} cm from the wire. Use ε₀ = 8.85 × 10⁻¹² F/m.", r"E=\lambda/(2\pi\varepsilon_0 r)", "a/1e9/(2*pi*eps*b/100)", "N/C", "اختر أسطوانة محورية. يمر الفيض من السطح الجانبي وحده ويتناسب مع طول الأسطوانة.", "line")
model("23-sphere", "5:97 31:90 3:29", "An insulating sphere of radius {b} cm has a uniform volume charge of +{a} nC in total. Find E at radius {c} cm inside it. Use k = 8.99 × 10⁹ N·m²/C².", r"E=kQr/R^3", "k*a/1e9*(c/100)/(b/100)**3", "N/C", "داخل الكرة يتناسب الجزء المحصور من الشحنة مع مكعب نصف قطر سطح غاوس. بعد القسمة على مربع نصف القطر يتبقى تناسب خطي.", "gauss")

model("24-point", "5:98 10:95", "With zero potential at infinity, find V at {b} cm from a +{a} nC point charge. Use k = 8.99 × 10⁹ N·m²/C².", r"V=kq/r", "k*a/1e9/(b/100)", "V", "الجهد كمية قياسية تتناقص عكسيًا مع المسافة.", "radial")
model("24-work", "3:74 10:220", "A field moves a +{a} μC particle through a potential drop of {b} V. How much work does the field do in mJ?", r"W=q(V_i-V_f)", "a*b/1000", "mJ", "شغل المجال يساوي النقص في طاقة الوضع. حوّل من ميكروجول إلى ملّيجول.", "field")
model("24-plates", "20:540 3:91", "Two parallel plates have a potential difference of {a} V and spacing {b} mm. Find the uniform field magnitude.", r"E=|\Delta V|/d", "a*1000/b", "V/m", "حوّل المسافة إلى متر ثم اقسم فرق الجهد عليها.", "plates")
model("24-pair", "2:87 2:80 10:90", "A pair of +{a} nC and +{b} nC charges is separated by {c} cm. Find its potential energy relative to infinite separation. Use k = 8.99 × 10⁹ N·m²/C².", r"U=kq_1q_2/r", "k*a*b/1e18/(c/100)", "J", "احسب طاقة الزوج مرة واحدة. حاصل ضرب الشحنتين موجب.", "pair")
model("24-speed", "3:98 20:480 1:80", "A +{a} μC particle of mass {c} mg starts from rest and crosses a potential drop of {b} V. Neglect gravity. Find its final speed.", r"v=\sqrt{2q|\Delta V|/m}", "sqrt(2*a*b/c)", "m/s", "حوّل النقص في طاقة الوضع إلى طاقة حركية ثم خذ الجذر التربيعي.", "field")
model("24-gradient", "3:65 5:82 2:38", "The potential is V(x) = {a}x² + {b}x (SI units). Find the magnitude of Eₓ at x = {c} m.", r"|E_x|=|{-dV}/{dx}|", "2*a*c+b", "V/m", "اشتق الجهد بالنسبة للموقع. خذ القيمة المطلقة للمشتقة عند الموضع المطلوب.", "field")

model("25-charge", "2:98 5:120", "A {a} μF capacitor is connected to {b} V. Find the charge magnitude on one plate in μC.", r"Q=CV", "a*b", "μC", "السعة بالميكروفاراد مضروبة في الجهد بالفولت تعطي الشحنة بالميكروكولوم.", "plates")
model("25-series", "2:77 3:85", "Find the equivalent capacitance of {a} μF and {b} μF in series.", r"C_{eq}=C_1C_2/(C_1+C_2)", "a*b/(a+b)", "μF", "يتساوى مقدار الشحنة في التوالي. السعة المكافئة أصغر من أصغر سعة.", "capacitors")
model("25-parallel", "2:99 2:87 2:69", "Capacitors of {a}, {b} and {c} μF are connected in parallel. Find the equivalent capacitance.", r"C_{eq}=C_1+C_2+C_3", "a+b+c", "μF", "الجهد مشترك بين الفروع، فتُجمع السعات مباشرة.", "capParallel")
model("25-energy", "3:97 6:130", "How much energy in mJ is stored in a {a} μF capacitor charged to {b} V?", r"U=CV^2/2", "a*b**2/2000", "mJ", "ربّع الجهد واضرب في نصف السعة ثم حوّل الميكروجول إلى ملّيجول.", "plates")
model("25-dielectric", "3:95 2:18 2:12", "A parallel-plate capacitor has area {a} cm², gap {b} mm and a dielectric of relative permittivity {c} filling the gap. Find C in pF. Use ε₀ = 8.85 × 10⁻¹² F/m.", r"C=\kappa\varepsilon_0 A/d", "c*eps*a/10000/(b/1000)*1e12", "pF", "السعة تزداد بالعازل ومساحة التداخل وتقل بزيادة الفصل بين اللوحين.", "plates")
model("25-isolated", "25:450 2:24", "An isolated capacitor initially has {a} V across it. A dielectric with κ = {b} fills the gap. Find its new voltage.", r"V_f=V_i/\kappa", "a/b", "V", "ثبات الشحنة في المكثف المعزول يجعل الجهد يتناقص بنفس عامل زيادة السعة.", "plates")

model("26-current", "10:450 2:60", "A conductor transports {a} C in {b} s. What is the average current?", "I=Q/t", "a/b", "A", "اقسم الشحنة العابرة للمقطع على زمن مرورها.", "wire")
model("26-wire", "2:90 2:60 2:65", "A wire of length {a} m has resistivity {b} nΩ·m and cross-sectional area {c} mm². Find its resistance in mΩ.", r"R=\rho L/A", "a*b/c", "mΩ", "المقاومة تتناسب مع الطول وعكسيًا مع المساحة. قسمة النانو على عامل الملمتر المربع تعطي الملّي.", "wire")
model("26-ohm", "5:220 3:92", "A {b} Ω resistor is connected across {a} V. What current flows through it?", "I=V/R", "a/b", "A", "اقسم فرق الجهد على المقاومة بحسب قانون أوم.", "resistor")
model("26-power", "2:90 2:92", "A current of {a} mA flows through a {b} kΩ resistor. What is the dissipated power in mW?", "P=I^2R", "a**2*b", "mW", "مربع الملّي مضروبًا في الكيلو يعطي الملّي. حوّل الوحدات قبل الحساب أو استخدم هذه النسبة.", "resistor")
model("26-heating", "12:230 2:75 2:60", "A heater draws {b} A from a {a} V source for {c} min. Find the electrical energy consumed in kJ.", "U=VIt", "a*b*c*60/1000", "kJ", "اضرب القدرة بالواط في الزمن بالثواني ثم اقسم على ألف.", "resistor")
model("26-density", "2:99 2:82", "A wire carries {a} A uniformly over {b} mm². Find the current density in A/m².", "J=I/A", "a*1e6/b", "A/m²", "كل مليمتر مربع يعادل جزءًا من مليون من المتر المربع.", "wire")

model("27-series", "6:120 2:80 3:92", "A {a} V ideal battery is connected to {b} Ω and {c} Ω in series. Find the loop current.", "I=V/(R_1+R_2)", "a/(b+c)", "A", "اجمع المقاومتين ثم طبق قانون أوم على الحلقة.", "series")
model("27-parallel", "2:91 2:80", "Find the equivalent resistance of {a} Ω and {b} Ω in parallel.", "R_{eq}=R_1R_2/(R_1+R_2)", "a*b/(a+b)", "Ω", "اجمع مقلوبي المقاومتين ثم اقلب المجموع.", "parallel")
model("27-terminal", "12:120 2:68 1:15", "A battery with emf {a} V and internal resistance {c} Ω powers a {b} Ω load. Find the terminal voltage.", r"V=\mathcal E R/(R+r)", "a*b/(b+c)", "V", "احسب التيار باستخدام مجموع المقاومتين ثم اضربه في مقاومة الحمل الخارجي.", "series")
model("27-divider", "10:240 2:60 3:72", "A series divider of R₁ = {b} Ω and R₂ = {c} Ω is across {a} V. Find the voltage across R₂.", "V_2=VR_2/(R_1+R_2)", "a*c/(b+c)", "V", "يتوزع الجهد بنسبة المقاومات لأن التيار يمر فيهما بالتساوي.", "series")
model("27-tau", "2:95 3:96", "A {a} kΩ resistor charges a {b} μF capacitor. Find the RC time constant in ms.", r"\tau=RC", "a*b", "ms", "اضرب المقاومة في السعة. الكيلو مضروبًا في الميكرو يعطي الملّي.", "rc")
model("27-discharge", "20:180 2:45 2:60 1:65", "A capacitor of {b} μF initially at {a} V discharges through {c} kΩ. Find its voltage after {d} ms.", r"V=V_0e^{-t/(RC)}", "a*exp(0-d/(b*c))", "V", "احسب ثابت الزمن بالملّي ثانية ثم عوّض في منحنى التفريغ الأسي.", "rc")

model("28-force", "2:92 4:80 11:80 12:89", "A +{a} μC particle travels at {b} km/s in a {c} mT field at {d}° to B. Find the magnetic force magnitude in μN.", r"F=|q|vB\sin\theta", "a*b*c*sin(d*pi/180)", "μN", "تساهم المركبة العمودية للسرعة فقط. يتلاشى عامل الكيلو مع عامل الملّي.", "magnetic")
model("28-orbit", "5:88 7:98 2:65 2:50", "An ion of mass {a} × 10⁻²⁷ kg and charge +{b} × 10⁻¹⁹ C moves at {c} km/s perpendicular to a {d} mT field. Find its orbit radius in cm.", r"r=mv/(|q|B)", "a*c/(b*d)", "cm", "ساوِ القوة المغناطيسية بالقوة المركزية ثم حوّل نصف القطر من متر إلى سنتيمتر.", "orbit")
model("28-wire", "2:68 15:98 10:96", "A straight wire carries {a} A. A {b} cm segment is perpendicular to a {c} mT field. Find its magnetic force in mN.", "F=ILB", "a*b*c/100", "mN", "حوّل طول الجزء الموجود في المجال إلى متر واستعمل جيب الزاوية القائمة.", "magnetic")
model("28-selector", "10:780 2:80", "A velocity selector has crossed fields E = {a} V/m and B = {b} mT. Find the speed of an undeflected ion in km/s.", "v=E/B", "a/b", "km/s", "تتعادل القوتان الكهربائية والمغناطيسية وتُختصر الشحنة من الطرفين.", "magnetic")
model("28-torque", "10:125 2:60 7:94 5:96", "A {a}-turn loop of area {b} cm² carries {c} A in a {d} mT field. Find the maximum magnetic torque in mN·m.", r"\tau_{max}=NIAB", "a*b*c*d/10000", "mN·m", "يبلغ العزم أقصاه عندما يكون العمودي على الحلقة متعامدًا مع المجال.", "coil")
model("28-moment", "5:450 2:80 2:90", "A {a}-turn loop carries {b} A. Its area is {c} cm². Find the magnetic dipole moment.", r"\mu=NIA", "a*b*c/10000", "A·m²", "حوّل مساحة اللفة الواحدة إلى متر مربع ثم اضرب بالتيار وعدد اللفات.", "coil")

model("29-wire", "2:95 2:82", "A long straight wire carries {a} A. Find B at {b} cm from the wire in μT. Use μ₀ = 4π × 10⁻⁷ T·m/A.", r"B=\mu_0 I/(2\pi r)", "mu*a/(2*pi*b/100)*1e6", "μT", "يتساوى مقدار المجال على محيط دائرة مركزها السلك. اقسم على محيطها بالمتر.", "around")
model("29-loop", "2:75 3:55 2:70", "A flat circular coil of {a} turns and radius {b} cm carries {c} A. Find B at the center in mT. Use μ₀ = 4π × 10⁻⁷ T·m/A.", r"B=\mu_0 NI/(2R)", "mu*a*c/(2*b/100)*1000", "mT", "اجمع مساهمة كل لفة عند المركز واستعمل نصف القطر بالمتر.", "coil")
model("29-solenoid", "150:850 2:60 42:97", "A long air-core solenoid has {a} turns along {c} cm and carries {b} A. Find the interior field in mT. Use μ₀ = 4π × 10⁻⁷ T·m/A.", r"B=\mu_0 NI/\ell", "mu*a*b/(c/100)*1000", "mT", "احسب عدد اللفات في المتر ثم اضرب بالتيار والنفاذية.", "coil")
model("29-wires", "2:64 2:78 2:95", "Two long parallel wires carry {a} A and {b} A in the same direction at separation {c} cm. Find the attractive force per length in μN/m. Use μ₀ = 4π × 10⁻⁷ T·m/A.", r"F/\ell=\mu_0 I_1 I_2/(2\pi d)", "mu*a*b/(2*pi*c/100)*1e6", "μN/m", "احسب مجال السلك الأول عند الثاني ثم اضرب في تيار السلك الثاني.", "wires")
model("29-toroid", "50:700 2:50 5:60", "An ideal air-core toroid has {a} turns carrying {b} A. Find B inside the winding at a radius of {c} cm in mT. Use μ₀ = 4π × 10⁻⁷ T·m/A.", r"B=\mu_0 NI/(2\pi r)", "mu*a*b/(2*pi*c/100)*1000", "mT", "طبّق قانون أمبير على مسار دائري يحصر تيار جميع اللفات.", "around")
model("29-ampere", "30:180 2:28", "An Amperian loop encloses {a} A out of the page and {b} A into it. Find the magnitude of the circulation of B in μT·m. Use μ₀ = 4π × 10⁻⁷ T·m/A.", r"\left|\oint \vec B\cdot d\vec s\right|=\mu_0|I_1-I_2|", "mu*(a-b)*1e6", "μT·m", "التياران متعاكسان في الاتجاه. اضرب الفرق بينهما في النفاذية.", "around")

model("30-flux", "22:390 5:98 11:80", "A uniform {a} mT field is at {c}° to the normal of a {b} cm² loop. Find the magnetic flux in μWb.", r"\Phi_B=BA\cos\theta", "a*b*cos(c*pi/180)/10", "μWb", "استعمل زاوية المجال مع العمودي على الحلقة ثم حوّل الناتج إلى ميكروويبر.", "flux")
model("30-emf", "5:340 2:91 3:95", "In a {a}-turn coil, flux per turn drops by {b} mWb in {c} ms. Find the magnitude of the average induced emf.", r"|\mathcal E|=N|\Delta\Phi_B|/\Delta t", "a*b/c", "V", "استعمل تغير الفيض في لفة واحدة ثم اضرب معدل التغير في عدد اللفات.", "coil")
model("30-rod", "4:98 5:98 2:60", "A {b} cm rod moves at {c} m/s through a {a} mT field. The rod, field and velocity are mutually perpendicular. Find the motional emf in mV.", r"|\mathcal E|=B\ell v", "a*b*c/100", "mV", "يقطع القضيب خطوط المجال بزاوية قائمة. اضرب المجال في الطول بالمتر والسرعة.", "magnetic")
model("30-generator", "10:220 15:99 10:90 5:90", "A {a}-turn generator coil of area {b} cm² rotates at {d} rad/s in a {c} mT field. Its axis of rotation is perpendicular to B. Find the peak emf in mV.", r"\mathcal E_{max}=NAB\omega", "a*b*c*d/10000", "mV", "يبلغ معدل تغير الفيض قيمته العظمى حين يوازي المجال مستوى الحلقة.", "coil")
model("30-current", "2:76 2:90 4:69", "A single loop of resistance {c} Ω experiences a flux increase of {a} mWb in {b} ms at a constant rate. Find the induced current magnitude.", r"I=|\Delta\Phi_B|/(R\Delta t)", "a/(b*c)", "A", "استعمل قانون فاراداي لإيجاد القوة الدافعة واقسمها على مقاومة الحلقة.", "coil")
model("30-rate", "2:92 3:85 5:80", "A uniform perpendicular field through a {a}-turn coil of area {b} cm² increases at {c} T/s. Find the magnitude of the induced emf in mV.", r"|\mathcal E|=NA|dB/dt|", "a*b*c/10", "mV", "المساحة ثابتة والمجال عمودي. التغير في الفيض ينتج من تغير شدة المجال وحدها.", "coil")

model("31-self", "2:95 2:69 2:75", "Current in a {a} mH inductor rises by {b} A uniformly over {c} ms. Find the induced emf magnitude.", r"|\mathcal E|=L|\Delta I/\Delta t|", "a*b/c", "V", "الحث الذاتي يقاوم تغير التيار. استخدم مقدار الميل مع معامل الحث.", "coil")
model("31-energy", "5:98 2:79", "A {a} mH inductor carries {b} A. Find its stored energy in mJ.", "U=LI^2/2", "a*b**2/2", "mJ", "الطاقة المختزنة في المجال المغناطيسي تتناسب مع مربع شدة التيار.", "coil")
model("31-tau", "10:880 2:98", "A series RL circuit has inductance {a} mH and total resistance {b} Ω. Find its time constant in ms.", r"\tau=L/R", "a/b", "ms", "تقسيم الحث بالملّي هنري على المقاومة بالأوم يعطي الزمن بالملّي ثانية.", "coil")
model("31-mutual", "5:99 10:960", "Two coils have mutual inductance {a} mH. The current in the first changes at {b} A/s. Find the magnitude of the emf induced in the second in mV.", r"|\mathcal E_2|=M|dI_1/dt|", "a*b", "mV", "اضرب الحث المتبادل في معدل تغير تيار الملف الأول.", "coil")
model("31-oscillation", "10:280 2:88", "An ideal LC circuit has L = {a} mH and C = {b} μF. Find the oscillation frequency in Hz.", r"f=1/(2\pi\sqrt{LC})", "1/(2*pi*sqrt(a*b/1e9))", "Hz", "حوّل الحث والسعة إلى الوحدات الدولية ثم خذ مقلوب الزمن الدوري.", "wave")
model("31-linked", "10:420 2:79 2:55", "Each of {a} turns links {b} μWb when the current is {c} A. Assuming a linear core, find the inductance in μH.", r"L=N\Phi_B/I", "a*b/c", "μH", "اقسم مجموع الفيض المرتبط باللفات على التيار المولد له.", "coil")

model("32-rms", "30:480 5:99", "A sinusoidal source has peak voltage {a} V at {b} Hz. Find the rms voltage.", r"V_{rms}=V_{max}/\sqrt 2", "a/sqrt(2)", "V", "تعتمد القيمة الفعالة للموجة الجيبية على سعتها، والتردد معطى زائد.", "wave")
model("32-inductive", "10:480 2:99", "Find the inductive reactance of a {b} mH coil at {a} Hz.", r"X_L=2\pi fL", "2*pi*a*b/1000", "Ω", "حوّل الملّي هنري إلى هنري ثم اضرب في التردد الزاوي.", "wave")
model("32-capacitive", "5:470 2:92", "Find the capacitive reactance of a {b} μF capacitor at {a} Hz.", r"X_C=1/(2\pi fC)", "1e6/(2*pi*a*b)", "Ω", "حوّل الميكروفاراد إلى فاراد واحسب مقلوب حاصل ضرب السعة والتردد الزاوي.", "wave")
model("32-impedance", "4:88 42:125 4:41", "A series RLC circuit has R = {a} Ω, Xₗ = {b} Ω and X꜀ = {c} Ω. Find the impedance magnitude.", r"Z=\sqrt{R^2+(X_L-X_C)^2}", "sqrt(a**2+(b-c)**2)", "Ω", "اطرح المفاعلتين أولًا ثم اجمع مربع الفرق ومربع المقاومة وخذ الجذر.", "wave")
model("32-power", "30:420 2:72 10:80", "An AC load draws {b} A rms at {a} V rms. The current lags the voltage by {c}°. Find the average power.", r"P=V_{rms}I_{rms}\cos\phi", "a*b*cos(c*pi/180)", "W", "عامل القدرة هو جيب تمام فرق الطور. اضربه في حاصل ضرب القيمتين الفعالتين.", "wave")
model("32-transformer", "100:850 20:240 30:240", "An ideal transformer has {a} primary turns and {b} secondary turns. The primary rms voltage is {c} V. Find the secondary rms voltage.", "V_s=V_p N_s/N_p", "c*b/a", "V", "نسبة الجهد الثانوي إلى الابتدائي تعادل نسبة عدد اللفات.", "coil")


def parameters(model, index):
    if index < 0 or index >= model.size:
        raise ValueError("Index outside the parameter grid")
    code = (index * model.stride + model.size // 3) % model.size
    values = dict(CONSTANTS)
    for name, (lo, hi) in zip("abcd", model.bounds):
        code, remainder = divmod(code, hi - lo + 1)
        values[name] = lo + remainder
    return values


def generate(chapter=None, count=15, seed=None):
    rng = random.Random(seed)
    candidates = [m for m in models if chapter is None or m.chapter == chapter]
    if not candidates or count < 1 or count > sum(m.size for m in candidates):
        raise ValueError("Invalid chapter or set size")
    cursor = {m.id: rng.randrange(m.size) for m in candidates}
    used = {m.id: 0 for m in candidates}
    while count:
        rng.shuffle(candidates)
        for item in candidates:
            if used[item.id] >= item.size:
                continue
            index = (cursor[item.id] + used[item.id]) % item.size
            used[item.id] += 1
            values = parameters(item, index)
            value = solve(item.tree, values)
            assert value > 0 and math.isfinite(value)
            options = [1, *rng.sample([0.5, 2, 1.5, 0.1, 10, 0.75, 1.25, 4, 0.25], 3)]
            rng.shuffle(options)
            yield dict(id=f"sim-{item.id}-{index}", chapter=item.chapter, text=item.text.format(**values),
                       answer=options.index(1), options=[f"{value*f:.4g} {item.unit}" for f in options],
                       explanation=f"{item.hint} ${item.formula}$ ← {value:.4g} {item.unit}")
            count -= 1
            if count == 0:
                return


def build():
    path = ROOT / "simulator.js"
    script = path.read_text(encoding="utf-8")
    marker = "// Generated content ends here"
    if marker not in script:
        raise ValueError("Missing simulator runtime")
    payload = {"topics": CHAPTERS, "constants": CONSTANTS, "models": [vars(m) for m in models]}
    header = "// Generated by generator.py --build. Edit the model definitions there.\n(() => {\nconst catalogue = "
    path.write_text(header + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n" +
                    marker + script.split(marker, 1)[1], encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chapter", type=int, choices=CHAPTERS)
    parser.add_argument("--count", type=int, default=15)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()
    if args.build:
        build()
    else:
        print(json.dumps(list(generate(args.chapter, args.count, args.seed)), indent=2))
