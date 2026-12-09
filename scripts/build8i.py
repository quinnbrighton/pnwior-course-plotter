"""Stage 8i: move the map buttons into a sidebar on the chart."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
i=body.index('      <div class="mapsel" role="group" aria-label="Map layer" id="mapsel">');j=body.index('</div>',i)+len('</div>\n')
body=body[:i]+body[j:]
rep('<div class="rose" id="rose"></div>','''<div class="rose" id="rose"></div>
        <div class="mapside">
          <button type="button" id="mapTog" aria-expanded="true" aria-controls="mapsel">Map</button>
          <div id="mapsel" role="group" aria-label="Map layer">
            <button type="button" data-m="rc">Route cost</button>
            <button type="button" data-m="cur">Current</button>
            <button type="button" data-m="wind">Wind</button>
            <button type="button" data-m="up">Upwind SOG</button>
            <button type="button" data-m="dn">Downwind SOG</button>
            <button type="button" data-m="exg">Excursion gain</button>
            <button type="button" data-m="vmh">Tack heatmap</button>
            <button type="button" data-m="none">None</button>
          </div>
        </div>''')
rep('.fld{stroke','''.mapside{position:absolute;left:10px;top:134px;display:flex;flex-direction:column;gap:4px;max-height:calc(100% - 180px);align-items:flex-start}
.mapside button{font-size:12.5px;padding:5px 9px;text-align:left;white-space:nowrap}
#mapTog{font-weight:600}
#mapsel{display:flex;flex-direction:column;gap:3px;overflow-y:auto}
#mapsel button{width:100%;background:color-mix(in srgb,var(--panel) 92%,transparent)}
#mapsel button[aria-pressed="true"]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.fld{stroke''')
rep("document.querySelectorAll('#mapsel button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===st.map));","document.querySelectorAll('#mapsel button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===st.map));{const open=st.sideOpen===undefined?innerWidth>=620:!!st.sideOpen,cur=document.querySelector('#mapsel button[data-m=\"'+st.map+'\"]');$('mapsel').hidden=!open;$('mapTog').setAttribute('aria-expanded',open);$('mapTog').textContent=open?'Map ▴':'Map: '+(cur?cur.textContent:'')+' ▾';}")
rep("$('mapsel').addEventListener('click',","$('mapTog').onclick=()=>{st.sideOpen=$('mapsel').hidden;renderAll();};\n$('mapsel').addEventListener('click',")
open(F,'w').write(body);print(len(body))
