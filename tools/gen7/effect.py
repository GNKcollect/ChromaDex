# Texte d'effet d'une attaque (repris de ../gen6/build_gen6.py) ; a besoin de rows, MOV, collections
SN = {1: 'PV', 2: 'Att', 3: 'Déf', 4: 'Att. Spé', 5: 'Déf. Spé', 6: 'Vit', 7: 'Préc.', 8: 'Esq.'}
AIL = {1: 'Paralysie', 2: 'Sommeil', 3: 'Gel', 4: 'Brûlure', 5: 'Empoisonnement', 6: 'Confusion', 7: 'Attraction', 8: 'Piège', 18: 'Vampigraine'}
META = {int(r['move_id']): r for r in rows('move_meta')}
STC = collections.defaultdict(list)
for r in rows('move_meta_stat_changes'): STC[int(r['move_id'])].append((int(r['stat_id']), int(r['change'])))
USER = {'7', '4', '5', '13', '15'}  # cibles : le lanceur / son camp
def effect(mid, v):
    r, m, o = MOV[mid], META.get(mid), []
    pr = int(v['priority'] or 0); dmg = r['damage_class_id'] != '1'
    if m:
        a = int(m['meta_ailment_id'] or 0); ac = int(m['ailment_chance'] or 0)
        if a in AIL: o.append(AIL[a] + (f' {ac} %' if ac and dmg else ''))
        if int(m['flinch_chance'] or 0): o.append(f"Peur {m['flinch_chance']} %")
        if STC[mid]:
            sc = int(m['stat_chance'] or 0); who = 'lanceur' if r['target_id'] in USER else 'cible'
            if dmg and m['meta_category_id'] == '7': who = 'lanceur'
            t = ', '.join(f"{SN[s]} {'+' if c > 0 else '−'}{abs(c)}" for s, c in STC[mid])
            o.append(f'{t} ({who})' + (f' {sc} %' if sc else ''))
        d = int(m['drain'] or 0)
        if d > 0: o.append(f'Drain {d} %')
        if d < 0: o.append(f'Recul {-d} %')
        if int(m['healing'] or 0) > 0: o.append(f"Soin {m['healing']} %")
        if int(m['crit_rate'] or 0) >= 6: o.append('Critique garanti')
        elif int(m['crit_rate'] or 0): o.append('Critique élevé')
        if m['min_hits']: o.append(f"{m['min_hits']}–{m['max_hits']} coups" if m['min_hits'] != m['max_hits'] else f"{m['min_hits']} coups")
    if pr: o.append(f"Priorité {'+' if pr > 0 else '−'}{abs(pr)}")
    return '|'.join(o)
