"""Composants additionnels pour les scénarios World."""
from scene import Frame,plant,color
from math import *
import random
def newset(f,loc,night,seed):
 from ville import arbre,box,iv,ink,coral,gold
 r=random.Random(seed)
 if loc=='foret':
  for j in range(-14,6):
   box(f,(0,-.17,j*1.6),(60,.33,1.601),'6DAB56')
   box(f,(.26*sin(j*.64),-.05,j*1.6),(3.8,.099,1.601),'D6AC78')
   for k in (-1,1):
    if j<3:
     arbre(f.child((k*r.uniform(3.55,5.1),0,j*1.6),scale=r.uniform(1,2.1)))
     arbre(f.child((k*r.uniform(7,10),0,j*1.6),scale=r.uniform(1.63,2.32)))
     for i in range(3):
      x=k*r.uniform(1.9,3.8);z=j*1.6+r.uniform(-.45,.45)
      box(f,(x,.18,z),(.032,.38,.032),'2B8652');f.o((x,.39,z),(.195,.146,.19),r.choice([iv,coral,gold]))
  return
 for j in range(-7,10):
  box(f,(0,-.1,j*.6),(12,.196,.594),['BD6E42','B96C47','B76945'][j%3])
 box(f,(0,3,-4.2),(12,6,.22),'468481')
 for j in range(-15,16):box(f,(j*.375,1,-4.05),(.033,2,.08),'345075')
 for s in (-1,1):
  box(f,(s*5.61,3,0),(.3,6,9),'FECC94')
 for y in [.11,2,5.7]:box(f,(0,y,-4),(12,.18,.18),iv)
 box(f,(0,3.6,-4),(3.5,2.64,.18),iv)
 box(f,(0,3.6,-3.86),(3.2,2.41,.108),'171B54' if night else '81CCFA',1)
 for j in range(-1,2):box(f,(j*.8,3.6,-3.77),(.079,2.45,.06),iv)
 box(f,(0,3.54,-3.76),(3.32,.08,.08),iv)
 for s in (-1,1):
  for j in range(4):box(f,(s*(1.55+j*.22),3.41,-3.55+.05*(j%2)),(.236,3.51,.25),['E56452','F58156'][j%2])
 for j in [-1,1]:
  plant(f,j*3.1,0,-2.36,1.66)
  box(f,(j*3.55,3.4,-3.86),(1.6,1.94,.18),ink)
  box(f,(j*3.55,3.4,-3.7),(1.41,1.74,.19),'F2A046')
  f.o((j*3.55,3.61,-3.56),(.71,.71,.22),iv,1)
  for i in range(4):box(f,(j*3.55,2.71+i*.117,-3.58),(1.4,.131,.08),['50426C','915B80','C05361','D56758'][i])
 for j in range(17):
  y=5.1+j*(j-16)*.009
  box(f,((j-8)*.39,y,-3.17),(.405,.031,.038),ink)
  f.o(((j-8)*.39,y-.082,-3.17),(.113,.173,.11),'FFCE66',1.45)
 f.b((0,.026,-.4),(4.97,.048,2.75),'C2454D',.5)
 if loc=='salon':
  f.b((0,.36,-1.96),(4.36,.63,1.23),'C55332',.44)
  f.b((0,1.03,-2.45),(4.32,1.36,.41),'F58A4B',.34)
  for j in [-1,0,1]:f.b((j*1.34,.677,-1.91),(1.31,.21,1.094),'FFAD54',.65)
  for j in [-1,1]:f.b((j*2.08,.75,-1.89),(.36,.79,1.41),'DF6737',.47)
 else:
  f.b((0,.28,-1.79),(3.93,.56,2.29),'743B35',.14)
  f.b((0,.63,-1.79),(3.91,.37,2.29),iv,.61)
  f.b((-1.29,.88,-1.8),(.96,.321,1.74),'F9DCD6',.811)
  f.b((.53,.81,-1.8),(2.93,.16,2.38),'436CCA',.58)
  for j in range(6):box(f,(-.65+.46*j,.895,-1.8),(.091,.011,2.32),'67BCD3')
