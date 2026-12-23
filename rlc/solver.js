// Static-site version of simulate.py. Vary the source; geometry and resistor stay fixed.
function solveRLC(peak, freq) {
  const rate=24000, dt=1/rate, z=.1/dt, g=.0001/dt, a=1/(z+12.6);
  const width=Math.round(rate/freq), history=new Float64Array(width*4);
  let v=0,i=0,temp=25,sx=0,sy=0,ix=0,iy=0;
  const events={}, frames=[], scope=[];
  for(let k=0;k<rate*6;k++){
    const t=k/rate, angle=2*Math.PI*t*freq,cos=Math.cos(angle),sin=Math.sin(angle);
    const u=(t<2?9:peak)*sin,R=220*(1+.0002*(temp-25));
    const b=events.open==null?1/(R+2.5):0,h=u-.68+z*i;
    if(k){
      // Active-set solve of the single node after eliminating the inductor.
      let w;
      for(let state=0;state<4;state++){
        const aa=state&1?0:a, bb=state&2?0:b;
        w=(g*v+aa*h+bb*1.85)/(g+aa+bb);
        if((aa?h>=w:h<=w)&&(!b||(bb?w>=1.85:w<=1.85)))break;
      }
      i=a*Math.max(0,h-w);v=w;
    }
    const led=b*Math.max(0,v-1.85),power=R*led*led;
    temp+=dt*(power-(temp-25)/320)/.034;
    if(power>.25)events.overload??=t;
    if(temp>=175)events.smoke??=t;
    if(temp>=255)events.open??=t;
    const j=k%width*4;
    sx+=u*cos-history[j];sy-=u*sin-history[j+1];
    ix+=i*cos-history[j+2];iy-=i*sin-history[j+3];
    history[j]=u*cos;history[j+1]=u*sin;history[j+2]=i*cos;history[j+3]=i*sin;
    if(k%10===0)scope.push([u,v,i,led]);
    if(k%400===0){
      const phase=k+1>=width&&Math.hypot(ix,iy)>1e-5&&Math.hypot(sx,sy)>1e-6?
        Math.atan2(iy*sx-ix*sy,ix*sx+iy*sy)*180/Math.PI:null;
      frames.push({frame:frames.length+1,time_s:t,source_V:u,voltage_V:v,current_A:i,led_A:led,
        phase_deg:phase,power_W:power,temp_C:temp,glow:Math.min(1,(led/.35)**.92),
        char:events.open?1:Math.min(1,Math.max(0,(temp-135)/120)),
        fault:events.open?'open':events.smoke?'smoke':power>.25?'overload':'normal'});
    }
  }
  return {fps:60,solver_Hz:rate,scope_Hz:2400,scope_columns:['source_V','voltage_V','current_A','led_A'],params:{peak,freq,ohms:220,L_H:.1,C_F:.0001,step_s:2},events,frames,scope};
}
