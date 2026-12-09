"""Stage 12: wind shear map, from the HRRR wind at 80 m against the wind at 10 m."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep("['cur','wind','up','dn'].includes(","['cur','wind','up','dn','shear'].includes(",0)
rep("['wind','up','dn'].includes(st.map)","['wind','up','dn','shear'].includes(st.map)",0)
rep("['rc','cur','wind','up','dn','exg','vmh','none'].includes(st.map)","['rc','cur','wind','up','dn','shear','exg','vmh','none'].includes(st.map)")
rep('<button type="button" data-m="dn">Downwind SOG</button>','<button type="button" data-m="dn">Downwind SOG</button>\n            <button type="button" data-m="shear">Wind shear</button>')
rep("function waterWind(w,c){","""function shearAt(p,ti){ // forecast wind at 80 m against 10 m: extra speed aloft and how far it is turned
  const lo=st.hrrr?hrAt(p,ti):null;if(!lo||!HR.u8)return null;const sv=[HR.u,HR.v];HR.u=HR.u8;HR.v=HR.v8;let hi;try{hi=hrAt(p,ti);}finally{HR.u=sv[0];HR.v=sv[1];}
  if(!hi)return null;const r=hi.kn/Math.max(lo.kn,0.5),al=Math.max(0,Math.log(Math.max(r,1e-3))/Math.log(8)),veer=((hi.d-lo.d+540)%360)-180;
  return{dk:hi.kn-lo.kn,lo:lo.kn,hi:hi.kn,veer,mast:(Math.pow(5,al)-1)*100,twist:veer*Math.log(5)/Math.log(8)};}
function waterWind(w,c){""")
rep("if(kind==='wind')v=wg.kn;","if(kind==='wind')v=wg.kn;\n      else if(kind==='shear'){const sh=shearAt(p,st.t);if(!sh)continue;v=sh.dk;}")
rep("dn:'Downwind SOG index · speed made good straight downwind, over the ground'}[kind]","dn:'Downwind SOG index · speed made good straight downwind, over the ground',shear:'Wind shear · how much more wind there is at 80 m than at 10 m'}[kind]")
rep("The polar assumes the spinnaker is up.'}[kind]","The polar assumes the spinnaker is up.',\n    shear:(HR.u8?'Colour is the forecast wind speed at 80 m minus the speed at 10 m, in knots, at the chart time. Yellow is the most shear on the chart: more wind aloft than on the water, the sign of a stable layer where the breeze up high is not mixing down, so expect more twist and patchy pressure. Dark purple is the least: a well-mixed breeze that is much the same from deck to masthead. Point at the chart for the turn in direction with height and a rough masthead-against-boom estimate. The arrows are the 10 m wind. This is the raw forecast, before any match to your observed wind.':'This forecast was loaded without the 80 m wind, so there is no shear to show.')}[kind]")
rep("return v!==v?'':'<br>'+{cur:'Current',wind:'Wind',up:'Upwind SOG index',dn:'Downwind SOG index'}[st.map]+': <b>'+v.toFixed(1)+' kn</b>';}","""if(v!==v)return'';
  if(st.map==='shear'){const s=shearAt(p,st.t);return s?'<br>Shear: <b>'+(s.dk>=0?'+':'')+s.dk.toFixed(1)+' kn</b> at 80 m ('+s.lo.toFixed(0)+' → '+s.hi.toFixed(0)+' kn), turned <b>'+Math.abs(Math.round(s.veer))+'° '+(s.veer>=0?'right':'left')+'</b> with height<br>Rough estimate, masthead against boom: '+Math.round(s.mast)+'% more wind, '+Math.abs(Math.round(s.twist))+'° '+(s.twist>=0?'right':'left'):'';}
  return'<br>'+{cur:'Current',wind:'Wind',up:'Upwind SOG index',dn:'Downwind SOG index'}[st.map]+': <b>'+v.toFixed(1)+' kn</b>';}""")
open(F,'w').write(body);print(len(body))
