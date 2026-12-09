"""Stage 21: link from the plotter to the local-knowledge map (lore.html, served beside the page)."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
a='A planning aid, not for navigation.</p>';assert body.count(a)==1
body=body.replace(a,'A planning aid, not for navigation.</p>')
open(F,'w').write(body);print(len(body))
