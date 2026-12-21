"""Depuis le runtime de production, contrôle sans synthèse."""
from world import *
from copy import deepcopy
s=json.loads((I/'Max.json').read_text())
s['direction']=True
p=s['plans'][1];del p['camera']
for a in p['acteurs']:del a['jeu']
acting.direct(s);cine.auto(s);check(s)
assert p['acteurs'][0]['jeu']=='accuse' and p['acteurs'][1]['jeu']=='proteste' and len(p['camera'])==7
for q in s['plans']:q['frames']=61
assert not acting.checkpaths(s)
z=deepcopy(s)
for a in z['plans'][1]['acteurs']:a['fin']=[-a['x'],0,0]
alert=acting.checkpaths(z)[0]
assert 0<alert['image']<60
print('Direction et alerte de croisement',alert)
z=deepcopy(s);z['plans'][-1]['chat']['p'][0]=6
try:render(z,z['plans'][-1],.5,180)
except ValueError as exc:
 assert 'hors de portée' in str(exc)
 print('Contre-test',exc)
else:raise AssertionError('chat hors de portée ignoré')
for u in [0,.5,1]:render(s,p,u,180)
print('Duo automatique OK')
