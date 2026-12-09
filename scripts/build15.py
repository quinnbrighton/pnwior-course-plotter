"""Stage 15: separate map layers for the wind at 10 m, the wind at 80 m, the shear in speed and the shear in angle."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep("['cur','wind','up','dn','shear'].includes(","['cur','wind','wind80','up','dn','shear','veer'].includes(",0)
rep("['wind','up','dn','shear'].includes(st.map)","['wind','wind80','up','dn','shear','veer'].includes(st.map)",0)
rep("['rc','cur','wind','up','dn','shear','exg','vmh','none'].includes(st.map)","['rc','cur','wind','wind80','up','dn','shear','veer','exg','vmh','none'].includes(st.map)")
rep('<button type="button" data-m="wind">Wind</button>','<button type="button" data-m="wind">Wind 10 m</button>\n            <button type="button" data-m="wind80">Wind 80 m</button>\n            <button type="button" data-m="shear">Shear speed</button>\n            <button type="button" data-m="veer">Shear angle</button>')
rep('\n            <button type="button" data-m="shear">Wind shear</button>','')
rep("else if(kind==='shear'){const sh=shearAt(p,st.t);if(!sh)continue;v=sh.dk;}","else if(kind==='shear'||kind==='wind80'||kind==='veer'){const sh=shearAt(p,st.t);if(!sh)continue;v=kind==='shear'?sh.dk:kind==='wind80'?sh.hi:sh.veer;}")
rep("$('fdLo').textContent=lo.toFixed(1)+' kn';$('fdMid').textContent=((lo+hi)/2).toFixed(1);$('fdHi').textContent=hi.toFixed(1)+' kn';","{const un=kind==='veer'?'°':' kn',fx=x=>kind==='veer'?(x>0?'+':'')+x.toFixed(0):x.toFixed(1);$('fdLo').textContent=fx(lo)+un;$('fdMid').textContent=fx((lo+hi)/2);$('fdHi').textContent=fx(hi)+un;}")
rep("wind:'Wind · pressure across the Sound'","wind:'Wind at 10 m · pressure across the Sound',wind80:'Wind at 80 m · the breeze aloft',veer:'Shear angle · how far the wind turns between 10 m and 80 m'")
rep("shear:'Wind shear · how much more wind there is at 80 m than at 10 m'","shear:'Shear speed · how much more wind there is at 80 m than at 10 m'")
rep("so there is no shear to show.')}[kind]","""so there is no shear to show.'),
    wind80:(HR.u8?'Colour is the forecast wind speed 80 m above the water at the chart time: yellow is the most, dark purple the least. The arrows and numbers are the 80 m wind too. Compare with the 10 m layer: where 80 m is strong and 10 m is not, the breeze has not mixed down to the water. This is the raw forecast, before any match to your observed wind.':'This forecast was loaded without the 80 m wind.'),
    veer:(HR.u8?'Colour is the forecast wind direction at 80 m minus the direction at 10 m, in degrees. Positive means the wind turns right (clockwise) as you go up, negative means it turns left. Yellow is the most right turn on the chart, dark purple the least (or the most left turn, if the scale goes negative). Large values mean more twist is needed in the sails and that gusts reaching the water arrive from a different direction than the lulls. The arrows are the 10 m wind. This is the raw forecast, before any match to your observed wind.':'This forecast was loaded without the 80 m wind.')}[kind]""")
rep("if(st.map==='shear'){const s=shearAt(p,st.t);","if(['shear','veer','wind80'].includes(st.map)){const s=shearAt(p,st.t);")
rep("W=windAt(q,st.t);if(!W)continue;const dd=depthAt(q);","W0q=windAt(q,st.t),S8=st.map==='wind80'?shearAt(q,st.t):null,W=S8?{d:n360(W0q.d+S8.veer),kn:S8.hi}:W0q;if(!W)continue;const dd=depthAt(q);")
rep("return{dk:hi.kn-lo.kn,lo:lo.kn,hi:hi.kn,veer,","return{dk:hi.kn-lo.kn,lo:lo.kn,hi:hi.kn,d8:hi.d,veer,")
rep("W=S8?{d:n360(W0q.d+S8.veer),kn:S8.hi}:W0q","W=S8?{d:S8.d8,kn:S8.hi}:W0q")
open(F,'w').write(body);print(len(body))
