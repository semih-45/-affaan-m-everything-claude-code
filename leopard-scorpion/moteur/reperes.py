"""Instants clés de la vidéo, déduits de la voix : la même table sert à l'image et aux bruitages."""
import json, os
_M = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'son', 'montage.json')))
_P = {p['id']: p for p in _M['phrases']}; DUREE = _M['duree']
def d(i): return _P[i]['debut']
def f(i): return _P[i]['fin']
def mot(i, x, n=0):
    c = [m for m in _P[i]['mots'] if x.lower() in m['mot'].lower()]; assert c, (i, x, [m['mot'] for m in _P[i]['mots']]); return c[n]['debut']
def mix(a, b, p): return a + (b - a) * p
T = {}
# 1. accroche
T['bulle1'] = .50; T['croix'] = mot('01a', 'scorpion') - .05; T['phrase1'] = d('01b') + .12
# 2. le léopard fier, puis trois jours en accéléré
T['jour1'] = d('02') - .16; T['jours'] = mot('02', 'trois') - .15; T['mort0'] = mot('02', 'mort') - .05
_l = T['mort0'] - T['jours']; T['nuits'] = [T['jours'] + _l * (n + .48) / 3 for n in range(3)]
# 3. retour en arrière : la piqûre
T['retour'] = d('03') - .24; T['pique'] = mot('03', 'patte') + .12; T['cri0'] = d('04') - .07; T['troisjours'] = mot('04', 'trois')
# 4. le rire, 5. la nuit
T['rire0'] = d('05') - .18; T['nuit0'] = d('06') - .50; T['constel'] = mot('06', 'phrase') - .1; T['mal'] = mot('06', 'patte') - .1
# 6. matin, 7. la proie
T['matin0'] = d('07') - .18; T['cerf0'] = d('08') - .20; T['cerf1'] = d('09') + .75; T['sablier'] = d('09') - .02
# 8. troisième jour, 9. dernière nuit
T['jour3'] = d('11') - .20; T['nuit3'] = d('12') - .20; T['yeux'] = mot('12', 'fermé') - .05; T['noir'] = f('12') + .05
# 10. le scorpion revient ; le mensonge ; la plaie ; la vérité
T['retour_sco'] = d('13') - .55; T['surpris'] = mot('13', 'pas'); T['menti'] = d('14') - .05; T['nez'] = mot('14', 'menti'); T['bulle_venin'] = mot('14', 'Son') - .12; T['ploc'] = mot('14', 'tuer')
T['plaie'] = d('15') - .16; T['gueri'] = mot('15', 'refermée') - .05; T['verite'] = d('16') - .22; T['envol'] = mot('16', 'cru') - .05
# 11. et toi
T['toi'] = d('17') - .36; _p = mot('17', 'piqué'); T['dards'] = [_p, _p + .13, _p + .26]
T['reve'] = d('18') - .16; T['marchand'] = mot('18', 'On') - .10; T['depart'] = d('20') - .14
T['place'] = d('21') - .16; T['silence'] = mot('21', 'Tu') - .12
T['age'] = d('22') - .16; T['age_bulle'] = d('22') - .02; T['etagere'] = d('23') - .10
T['cafe'] = d('24') - .16; T['sac'] = mot('24', 'Toi') - .12
# 12. l'effet nocebo
T['nocebo'] = d('25') - .22; T['titre'] = mot('25', 'effet') - .05; T['ombre'] = mot('25', 'Quand') - .1
# 13. l'espoir, les trois rêves, la fin
T['espoir'] = d('26') - .34; T['paume'] = d('27') - .16; T['paume_ok'] = mot('27', 'refermée') - .05
T['boulangerie'] = f('27') + .20; _q = (DUREE - 3.15 - T['boulangerie']) / 3; T['chante'] = T['boulangerie'] + _q; T['voilier'] = T['chante'] + _q; T['fin_carte'] = T['fin'] = DUREE - 3.15; T['clic'] = T['fin_carte'] + 1.35
# battements de coeur : la nuit ils accélèrent, le dernier soir ils ralentissent puis s'arrêtent
C, G, u, e = [], [], T['mal'], .74
while u < T['matin0'] + .1: C.append(u); G.append(.62 + .22 * len(C) / 5); u += e; e *= .93
u = T['matin0'] + .45
while u < T['cerf0']: C.append(u); G.append(.38); u += .85
u = T['jour3'] + .5
while u < T['nuit3'] - .3: C.append(u); G.append(.42); u += 1.02
for u, g in ((.35, .55), (1.45, .46), (2.75, .34)): C.append(T['nuit3'] + u); G.append(g)
T['coeur'], T['coeur_g'] = C, G
if __name__ == '__main__':
    for k, v in T.items(): print(f'{k:12}', [round(x, 2) for x in v] if isinstance(v, list) else round(v, 2))
