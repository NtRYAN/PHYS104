(() => {
  const experiments = [
    ['المجال الكهربائي', 'المسافة عن الشحنة', 'cm', 10, 50, 25, 'E = k Q / r²', 'N/C',
      r => 8.99e9 * 2e-9 / (r / 100) ** 2,
      'شحنة نقطية موجبة مقدارها 2 nC في الفراغ. الأسهم تبيّن اتجاه المجال الذي تؤثر به على شحنة اختبار موجبة.',
      'ضاعف المسافة من 20 إلى 40 سم. تنخفض شدة المجال إلى الربع لأن المجال يتوزع على سطح تزداد مساحته مع مربع نصف القطر.'],
    ['قانون غاوس', 'الشحنة المحصورة', 'nC', -8, 8, 3, 'Φ = Qᵢₙ / ε₀', 'N·m²/C',
      q => q * 1e-9 / 8.854e-12,
      'الدائرة المرسومة مقطع لسطح كروي مغلق. التدفق يقيس صافي المجال العابر للسطح باتجاه الخارج.',
      'غيّر إشارة الشحنة. تصبح الأسهم للداخل ويصير التدفق سالبًا. عند الصفر يختفي المجال هنا لغياب أي شحنة أخرى.'],
    ['الجهد الكهربائي', 'المسافة عن الشحنة', 'cm', 10, 50, 25, 'V = k Q / r', 'V',
      r => 8.99e9 * 2e-9 / (r / 100),
      'كل حلقة حول الشحنة الموجبة 2 nC تمثّل نقاطًا لها الجهد نفسه. مرجع الصفر عند اللانهاية.',
      'ضاعف نصف القطر. يهبط الجهد إلى النصف. تحريك شحنة على الحلقة نفسها لا يغيّر طاقة وضعها الكهربائية.'],
    ['المكثفات والعوازل', 'المسافة بين اللوحين', 'mm', 1, 9, 4, 'C = ε₀ A / d', 'pF',
      d => 8.854e-12 * .01 / (d * .001) * 1e12,
      'مساحة كل لوح 100 cm²، والفراغ بينهما عازل. المصدر يثبّت فرق الجهد. نفترض أن تأثير حواف اللوحين صغير.',
      'قرّب اللوحين. تزداد السعة ويخزّن المكثّف شحنة أكبر عند فرق الجهد نفسه، ويتجه المجال من الموجب إلى السالب.'],
    ['التيار والمقاومة', 'فرق الجهد', 'V', 0, 24, 12, 'I = V / R', 'A',
      v => v / 8,
      'موصل أومي مقاومته 8 Ω عند درجة حرارة ثابتة. النقاط البنفسجية تمثّل إلكترونات تنجرف بعكس اتجاه التيار الاصطلاحي.',
      'ارفع الجهد من 6 إلى 12 فولت. يتضاعف التيار ويتضاعف متوسط سرعة الانجراف في الموصل نفسه.'],
    ['دوائر التيار المستمر', 'المقاومة الثانية', 'Ω', 2, 30, 12, 'I = 12 / (6 + R₂)', 'A',
      r => 12 / (6 + r),
      'بطارية مثالية 12 V تغذّي مقاومتين على التوالي. النقاط تبيّن اتجاه التيار الاصطلاحي من الطرف الموجب عبر الدائرة الخارجية.',
      'زد المقاومة الثانية. يضعف التيار في الدائرة كلها، ويظل التيار في المقاومتين متساويًا لأن مسار الشحنات واحد.'],
    ['المجالات المغناطيسية', 'شدة المجال', 'mT', 2, 10, 4, 'r = m v / (q B)', 'm',
      b => 1.673e-27 * 1e5 / (1.602e-19 * b * .001),
      'يتحرّك بروتون بسرعة 100 km/s عموديًا على مجال منتظم داخل الشاشة. السهم الأزرق للسرعة، والبرتقالي للقوة المغناطيسية.',
      'زد شدة المجال. يصغر نصف قطر المسار. تبقى القوة نحو المركز وعمودية على السرعة، فتغيّر الاتجاه وتحافظ على مقدار السرعة.'],
    ['مصادر المجال المغناطيسي', 'شدة التيار', 'A', -10, 10, 5, 'B = μ₀ |I| / (2πr)', 'µT',
      i => 4 * Math.PI * 1e-7 * Math.abs(i) / (2 * Math.PI * .05) * 1e6,
      'نقيس المجال على بعد 5 cm من سلك مستقيم طويل. النقطة تعني تيارًا نحوك، والعلامة × تعني تيارًا إلى داخل الشاشة.',
      'اعكس اتجاه التيار. تتبدّل جهة دوران المجال حول السلك وفق قاعدة اليد اليمنى. شدة المجال تعتمد على مقدار التيار.'],
    ['قانون فاراداي', 'معدل تغيّر التدفق', 'mWb/s', -10, 10, 5, 'ε = −N ΔΦ / Δt', 'mV',
      rate => -10 * rate,
      'للملف عشر لفات. اخترنا الاتجاه الموجب للتدفق نحو اليمين. الأسهم العليا تعرض التغيّر، والسفلى تعرض اتجاه المجال المستحث عند إغلاق الدائرة.',
      'عند ثبات التدفق تنعدم القوة الدافعة. اعكس التغيّر فتنعكس إشارة القوة الدافعة وفق قانون لنز.'],
    ['الحث الذاتي', 'معدل تغيّر التيار', 'A/s', -12, 12, 6, 'ε = −L ΔI / Δt', 'V',
      rate => -.25 * rate,
      'معامل الحث الذاتي للملف 0.25 H. السهم العلوي يشير إلى تغيّر التيار، والسفلي إلى قطبية القوة الدافعة المستحثة على محور مرجعي.',
      'حرّك المؤشر إلى الصفر. يختفي جهد الحث عند ثبات التيار، حتى إذا كانت قيمة التيار كبيرة.'],
    ['دوائر التيار المتردد', 'التردد', 'Hz', 25, 100, 50, 'V(t) = 170 sin(2πft)', 'V',
      (f, t) => 170 * Math.sin(2 * Math.PI * f * t),
      'جهد جيبي بسعة 170 V. يعرض المحور الأفقي 40 ms، ونقطة القياس تتحرك بالتصوير البطيء. القراءة هي الجهد اللحظي.',
      'ارفع التردد من 50 إلى 100 هرتز. يتضاعف عدد الدورات في النافذة نفسها مع بقاء القيمة العظمى ثابتة.']
  ];

  const blue = '#b3a7ff', gold = '#f2ff00', purple = '#ddd6ff', white = '#edf8ff';
  const TAU = Math.PI * 2;
  const format = n => Number(n.toPrecision(4)).toLocaleString('en-US',{maximumFractionDigits:5});
  let release = () => {};

  // Blender mesh in a transparent Three.js overlay. The 2D section view stays
  // available on browsers without graphics acceleration or local module access.
  async function renderCoil(host, signal) {
    const [THREE, mesh] = await Promise.all([
      import('./lab/three.webgpu.min.js'),
      fetch('lab/coil.json',{signal}).then(response => response.json())
    ]);
    if (signal.aborted) return;
    const scene = new THREE.Scene();
    const camera = new THREE.OrthographicCamera(-320,320,180,-180,.1,1200);
    camera.position.z = 500;
    const renderer = new THREE.WebGPURenderer({antialias:true,alpha:true});
    renderer.setSize(960,540,false);
    renderer.setClearColor(0,0);
    await renderer.init();
    if (signal.aborted) { renderer.dispose(); return; }
    const tube = new THREE.BufferGeometry();
    tube.setAttribute('position',new THREE.Float32BufferAttribute(mesh.positions,3));
    tube.setIndex(mesh.indices);
    tube.computeVertexNormals();
    const material = new THREE.MeshStandardMaterial({color:0xff8940,roughness:.38,metalness:.35});
    const coil = new THREE.Mesh(tube,material);
    scene.add(coil,new THREE.AmbientLight(0xffedd8,.85));
    for(const [x,y,z,color] of [[-4,5,4,0xffffff],[4,-1,-2,0x66cfff],[3,0,6,0xf4b38b]]) {
      const lamp = new THREE.DirectionalLight(color,2.4);
      lamp.position.set(x,y,z);
      scene.add(lamp);
    }
    coil.rotation.y = -.27;
    coil.rotation.z = .09;
    renderer.render(scene,camera);
    host.append(renderer.domElement);
    signal.addEventListener('abort',()=>{
      renderer.domElement.remove();
      tube.dispose();
      material.dispose();
      renderer.dispose();
    },{once:true});
    return t=>{
      coil.rotation.y = -.27+.14*Math.sin(t*.8);
      renderer.render(scene,camera);
    };
  }

  function draw(ctx, chapter, value, t, hasMesh) {
    const {cos,sin,abs,sign} = Math;
    ctx.clearRect(0,0,640,360);
    function line(x1,y1,x2,y2,color=blue,width=1.5) {
      ctx.strokeStyle=color;
      ctx.lineWidth=width;
      ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke();
    }
    function arrow(x,y,dx,dy,color=blue) {
      const angle=Math.atan2(dy,dx);
      line(x,y,x+dx,y+dy,color,2.4);
      for(const s of [-.55,.55]) line(x+dx,y+dy,x+dx-9*cos(angle+s),y+dy-9*sin(angle+s),color,2.4);
    }
    function circle(x,y,r,color,fill=false) {
      ctx.beginPath();ctx.arc(x,y,r,0,TAU);
      if(fill){ctx.fillStyle=color;ctx.fill();}
      else {ctx.lineWidth=1.6;ctx.strokeStyle=color;ctx.stroke();}
    }
    function glow(x,y,r,color) {
      ctx.shadowColor=color;ctx.shadowBlur=15;
      circle(x,y,r,color,true);
      ctx.shadowBlur=0;
    }
    function label(x,y,text,color=white,size=17) {
      ctx.font='600 '+size+'px system-ui';
      ctx.fillStyle=color;ctx.textAlign='center';ctx.textBaseline='middle';
      ctx.fillText(text,x,y);
    }
    function particle(x,y,r,color,symbol) {
      glow(x,y,r,color);
      label(x,y,symbol,'#08121f',r*1.45);
    }
    function movingArrow(y,direction,color) {
      if(!direction) return;
      arrow(175+145*(1-direction),y,290*direction,0,color);
      for(let i=0;i<6;i++) glow(175+290*((i/6+t*.18*direction+100)%1),y,3,color);
    }
    if(chapter<=24) {
      const gauss=chapter===23;
      const r=gauss?115:value*3;
      const direction=gauss?sign(value):1;
      const color=direction<0?purple:blue;
      if(chapter===24) {
        for(let i=1;i<=7;i++) circle(320,180,22*i,'#c0aeff40');
      } else if(direction) {
        const rays=gauss?abs(value)*4:16;
        for(let i=0;i<rays;i++) {
          const a=TAU*i/rays;
          const x=cos(a), y=sin(a);
          line(320,180,320+165*x,180+165*y,color+'55');
          const radius=50+95*((t*.18*direction+100)%1);
          arrow(320+radius*x,180+radius*y,direction*13*x,direction*13*y,color);
        }
      }
      circle(320,180,r,color);
      if(!gauss) {
        const angle=chapter===24?t*.7:0;
        const x=320+r*cos(angle), y=180+r*sin(angle);
        line(320,180,x,y,gold,2);
        glow(x,y,6,gold);
        label(x+34,y-12,value+' cm',gold);
      }
      particle(320,180,18,color,direction===0?'0':direction>0?'+':'−');
    }
    if(chapter===25) {
      const half=18*value+28;
      for(let s of [-1,1]){
        const x=320+s*half;
        line(x,55,x,305,s<0?gold:blue,8);
        for(let i=0;i<7;i++)label(x+20*s,75+i*35,s<0?'+':'−',s<0?gold:blue,22);
      }
      for(let i=0;i<7;i++) {
        const y=75+i*35;
        arrow(330-half,y,2*half-20,0,blue);
        glow(330-half+(2*half-20)*(t*.4%1),y,2.8,blue);
      }
      label(320,32,'d = '+value+' mm');
    }
    if(chapter===26) {
      ctx.fillStyle='#4ae5ff13';ctx.fillRect(68,106,504,148);
      for(const y of [106,254])line(68,y,572,y);
      for(let i=0;i<42;i++) {
        const offset=(i*137.23-t*value*6)%490;
        glow(75+(offset+490)%490,121+(i%6)*23+5*sin(i+t*3),4,purple);
      }
      if(value) {
        arrow(246,60,148,0,gold);label(320,39,'I',gold);
        arrow(394,297,-148,0,purple);label(320,322,'e⁻',purple);
      }
      label(44,180,'+',gold,24);label(596,180,'−',blue,24);
    }
    if(chapter===27) {
      const corners=[[100,66],[540,66],[540,286],[100,286],[100,66]];
      for(let i=0;i<4;i++) line(...corners[i],...corners[i+1],blue+'99',3);
      for(let i=0;i<24;i++) {
        const u=(i*55+t*1200/(6+value))%1320;
        const [x,y]=u<440?[100+u,66]:u<660?[540,u-374]:u<1100?[1200-u,286]:[100,1386-u];
        glow(x,y,3,blue);
      }
      for(let i=0;i<2;i++) {
        const x=220+200*i;
        ctx.fillStyle='#0b1b2a';ctx.fillRect(x-45,47,90,38);
        for(let j=0;j<8;j++)line(x-44+j*11,66+(j%2?11:-11),x-33+j*11,66+(j%2?-11:11),gold,3);
        label(x,30,(i?value:6)+' Ω',gold);
        label(x,116,format(12*(i?value:6)/(value+6))+' V');
      }
      ctx.clearRect(70,142,60,66);line(70,162,130,162,white,5);line(84,188,116,188,white,4);
      line(100,142,100,162);line(100,188,100,208);
      label(52,158,'+',gold);label(52,188,'−',blue);label(159,174,'12 V');
      arrow(365,250,-90,0);label(320,224,'I',blue);
    }
    if(chapter===28) {
      for(let i=0;i<11;i++)for(let j=0;j<6;j++)label(70+50*i,50+52*j,'×','#8ba6bb66',19);
      const a=-t*value*.45, radius=250/value;
      const x=320+radius*cos(a), y=180+radius*sin(a);
      circle(320,180,radius,blue+'aa');
      arrow(x,y,56*sin(a),-56*cos(a));
      arrow(x,y,-.85*radius*cos(a),-.85*radius*sin(a),gold);
      particle(x,y,10,white,'+');
    }
    if(chapter===29) {
      for(let i=1;i<=5;i++) {
        const radius=30*i;
        circle(320,180,radius,value?blue+'90':blue+'22');
        if(value)for(let j=0;j<4;j++) {
          const a=j*TAU/4-t*value*.18;
          arrow(320+radius*cos(a),180+radius*sin(a),14*sign(value)*sin(a),-14*sign(value)*cos(a));
        }
      }
      particle(320,180,18,gold,value===0?'0':value>0?'•':'×');
      label(510,180,'5 cm',white);
    }
    if(chapter===30||chapter===31) {
      movingArrow(52,sign(value),blue);movingArrow(307,-sign(value),gold);
      label(320,26,chapter===30?'ΔΦ / Δt':'ΔI / Δt',blue);label(320,334,chapter===30?'B induced':'ε',gold);
      if(!hasMesh) {
        ctx.beginPath();
        for(let i=0;i<=600;i++) {
          const theta=i*TAU/60;
          ctx.lineTo(175+i*290/600+18*cos(theta+.2*sin(t)),180+64*sin(theta));
        }
        ctx.strokeStyle=gold;ctx.lineWidth=5;ctx.stroke();
      }
    }
    if(chapter===32) {
      const wave=x=>180-116*sin(TAU*value*x*.04);
      line(64,180,576,180,'#a4bdd5');line(64,36,64,324,'#a4bdd5');
      for(let i=0;i<=4;i++)label(64+128*i,333,i*10+' ms');
      label(34,64,'170',gold);label(32,296,'−170',gold);
      for(let i=0;i<512;i++)line(64+i,wave(i/512),65+i,wave((i+1)/512),blue,3);
      const u=t%8/8,x=64+512*u;
      line(x,180,x,wave(u),gold,2);glow(x,wave(u),7,gold);
    }
  }
  window.openLab = function(root,chapter=22) {
    release();
    chapter=Number(chapter);
    if (!experiments[chapter-22]) chapter=22;
    const [name,control,unit,min,max,start,formula,resultUnit,calc,explain,challenge]=experiments[chapter-22];
    const controller=new AbortController();
    let animation, renderMesh, elapsed=0, last=performance.now();
    let playing=!matchMedia('(prefers-reduced-motion: reduce)').matches;
    release=()=>{controller.abort();cancelAnimationFrame(animation);};
    root.innerHTML=`
    <style>
    .lab104{direction:rtl;text-align:right;color:#e0f0ff;--ice:#c7bcff}
    .lab104 header,.lab104 .lab-row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;position:static;height:auto;background:none;padding:0}
    .lab104 .lab-layout{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(260px,1fr);gap:22px;align-items:start;margin-top:22px}
    .lab104 .lab-stage,.lab104 .lab-panel{border:1px solid #7edfff33;border-radius:20px;background:#16151e;padding:20px}
    .lab104 .lab-stage{background:radial-gradient(ellipse at center,#44397144,transparent 72%),#0d0c13;padding:clamp(8px,2vw,22px)}
    .lab104 .lab-canvas{width:100%;position:relative;aspect-ratio:16/9;background-image:radial-gradient(#8ccaff30 1px,transparent 1px);background-size:19px 19px;direction:ltr}
    .lab104 canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
    .lab104 .lab-result{font:600 clamp(20px,2.4vw,32px) monospace;color:var(--ice);direction:ltr;display:block;letter-spacing:-.03em}
    .lab104 .lab-formula{text-align:center;display:block;margin:10px auto 18px;font:500 clamp(17px,2.4vw,26px) Georgia,serif;color:#dcd6fd;direction:ltr}
    .lab104 button,.lab104 select{font:inherit;color:#e4f6ff;border:1px solid #91d7ff44;background:#242233;border-radius:12px;padding:9px 14px;max-width:100%;cursor:pointer}
    .lab104 h2,.lab104 h3{margin:0;color:#fff}
    .lab104 p{font-size:16px;line-height:1.95;margin:10px 0 20px;color:#c2d7e9}
    .lab104 .lab-panel p:last-child{margin-bottom:0}
    .lab104 .lab-adjust{padding:17px 6px 8px;border-top:1px solid #ffffff25}
    .lab104 input[type=range]{width:100%;direction:ltr;accent-color:var(--ice);margin:16px 0;cursor:pointer}
    .lab104 output{font:600 18px monospace;color:var(--ice)}
    .lab104 .lab-tools{display:flex;gap:8px}
    @media(max-width:800px){.lab104 .lab-layout{grid-template-columns:1fr}.lab104 button{font-size:14px}.lab104 .lab-row{gap:8px}}
    </style>
    <div class="lab104">
      <div class="lab-row"><h2>${name}</h2>
      <select aria-label="اختيار الفصل">${experiments.map(([title],i)=>'<option value="'+(i+22)+'" '+(i+22===chapter?'selected':'')+'>'+(i+22)+' · '+title+'</option>').join('')}</select></div>
      <div class="lab-layout">
        <div class="lab-stage">
          <div class="lab-canvas"><canvas width="1280" height="720" role="img" aria-label="${name}"></canvas></div>
          <div class="lab-adjust">
            <label class="lab-row">${control}<output dir="ltr"></output>
             <input type="range" min="${min}" max="${max}" value="${start}" aria-label="${control}">
            </label>
            <div class="lab-row"><div class="lab-tools"><button type="button" class="lab-pause"></button><button type="button" class="lab-reset">إعادة</button></div>
            <div class="lab-result"></div></div>
          </div>
        </div>
        <div class="lab-panel"><h3>الفكرة</h3><p>${explain}</p>
        <div class="lab-formula">${formula}</div><h3>جرّب بنفسك</h3><p>${challenge}</p></div>
      </div>
    </div>`;
    const lab=root.querySelector('.lab104');
    const get=s=>lab.querySelector(s);
    const ctx=get('canvas').getContext('2d');
    ctx.scale(2,2);
    const range=get('input'), output=get('output'), answer=get('.lab-result'), pause=get('.lab-pause');
    function pauseLabel() {pause.textContent=playing?'إيقاف مؤقت':'تشغيل';}
    pauseLabel();
    get('select').onchange=e=>window.openLab(root,Number(e.target.value));
    pause.onclick=()=>{ playing=!playing;pauseLabel(); };
    get('.lab-reset').onclick=()=>{ elapsed=0;range.value=start; };
    if(chapter===30||chapter===31) {
      renderCoil(get('.lab-canvas'),controller.signal).then(fn=>{renderMesh=fn;}).catch(()=>{ /* retain the cross-section */ });
    }
    let lastValue, lastElapsed, lastMesh;
    function frame(now) {
      if(!lab.isConnected){controller.abort();return;}
      if(playing)elapsed+=Math.min(.06,(now-last)/1000);
      last=now;
      const value=Number(range.value);
      if(lastValue!==value||lastElapsed!==elapsed||lastMesh!==renderMesh){
        output.textContent=value+' '+unit;
        const result=calc(value,(elapsed%8)/8*.04);
        answer.textContent=format(Math.abs(result)<1e-8?0:result)+' '+resultUnit;
        draw(ctx,chapter,value,elapsed,!!renderMesh);
        if(renderMesh)renderMesh(elapsed);
        lastValue=value;lastElapsed=elapsed;lastMesh=renderMesh;
      }
      animation=requestAnimationFrame(frame);
    }
    frame(last);
  };
})();
