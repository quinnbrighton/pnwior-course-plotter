"""Package the plotter as a standalone, unlisted web page: site/pnwior/index.html plus its three data files.
Copy the folder to <website root>/pnwior/ to serve it at /pnwior/."""
import os,shutil
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));O=R+'/site/pnwior';os.makedirs(O,exist_ok=True)
body=open(R+'/pnwior-course-plotter.html').read()
i=body.index('<title>');j=body.index('</title>')+len('</title>');title=body[i:j];body=body[:i]+body[j:]
body=body.replace('<meta name="claude:viewport-fit-sides" content="cover">\n','')
head='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow,noarchive">
'''+title+'''
<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style>
</head>
<body>
'''
open(O+'/index.html','w').write(head+body+'</body>\n</html>\n')
for f in ('pnwior-field.json','pnwior-depth.png','pnwior-local.json'):shutil.copyfile(R+'/'+f,O+'/'+f)
print('site/pnwior:',{f:os.path.getsize(O+'/'+f) for f in sorted(os.listdir(O))})
# the same page as a GitHub Pages site: Settings > Pages > Deploy from a branch > main, folder /docs
G=R+'/docs';os.makedirs(G,exist_ok=True)
for f in os.listdir(O):shutil.copyfile(O+'/'+f,G+'/'+f)
open(G+'/.nojekyll','w').write('');open(G+'/robots.txt','w').write('User-agent: *\nDisallow: /\n')
print('docs:',sorted(os.listdir(G)))
