from PIL import Image
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../feuille/entree/')
for a,b in(('large','large-loin'),('pres_large','large-ferme'),('pres_ouvert_large','large-ouvert'),('port','debout-loin'),('pres_port','debout-ferme'),('pres_ouvert_port','debout-ouvert')):
    if os.path.exists(a+'.png'):
        i=Image.open(a+'.png').convert('RGB'); i.save(D+b+'.webp',quality=90,method=6); print(b,i.size,os.path.getsize(D+b+'.webp')//1024,'Ko')
