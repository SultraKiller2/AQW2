import sys,json,re
from pathlib import Path
header=[
('Unlocks at Rank ', 'Desbloqueia no rank '),(' sec cooldown',' s de recarga'),
('Passive Ability','Habilidade passiva'),('True Damage','Dano verdadeiro'),('Physical','Física'),('Magical','Mágica'),('Hybrid','Híbrida'),
('long range','longo alcance'),('medium range','médio alcance'),('short range','curto alcance'),('infinite range','alcance infinito'),
(' hostile targets.', ' inimigos.'),(' friendly targets.', ' aliados.'),(' target.', ' alvo.'),('yourself.', 'você.')]
known={
'Chaos is the unpredictable power shrouded in mystery. Deals no damage and randomly applies up to 4 effects.':'O caos é um poder imprevisível envolto em mistério. Não causa dano e aplica até 4 efeitos aleatórios.',
'A basic attack, taught to all adventurers.':'Um ataque básico ensinado a todos os aventureiros.',
'A basic attack, taught to all adventurers':'Um ataque básico ensinado a todos os aventureiros',
'Effects last 10 seconds.':'Os efeitos duram 10 segundos.',
'Anguished: +50% damage taken (40%)':'Anguished (no alvo): +50% de dano recebido (40%)',
'Delusion: -40% Hit Chance (40%)':'Delusion (no alvo): -40% de chance de acerto (40%)',
'Impasse: -40% Dodge (40%)':'Impasse (no alvo): -40% de esquiva (40%)',
'Courageous: -40% Outgoing Damage to self (8%)':'Courageous (em você): -40% de dano causado (8%)',
'Cannot miss.':'Não pode errar.','Always hits.':'Sempre acerta.','Cannot crit.':'Não pode causar crítico.',
'Always crits.':'Sempre causa crítico.','Always hits and crits.':'Sempre acerta e causa crítico.',
}
stats={'Damage over Time':'dano periódico','Heal over Time':'cura periódica','Outgoing Damage':'dano causado','Incoming Damage':'dano recebido','Damage Taken':'dano recebido','Damage Resistance':'resistência a dano','Hit Chance':'chance de acerto','Crit Chance':'chance de crítico','Critical Strike Chance':'chance de crítico','Critical Chance':'chance de crítico','Critical Damage':'dano crítico','Crit Damage':'dano crítico','Physical Damage':'dano físico','Magical Damage':'dano mágico','Magic Damage':'dano mágico','Hybrid Damage':'dano híbrido','True Damage':'dano verdadeiro','Mana Cost':'custo de mana','Attack Power':'poder de ataque','Spell Power':'poder mágico','Healing Intake':'cura recebida','Heal Boost':'potência de cura','Dodge':'esquiva','Haste':'aceleração','Endurance':'resistência','Strength':'força','Intellect':'inteligência','Wisdom':'sabedoria','Dexterity':'destreza','Luck':'sorte','Health':'vida','Mana':'mana','Damage':'dano','Defense':'defesa','Physical':'físico','Magical':'mágico','Hybrid':'híbrido'}
starts=set("A An And Any Apply Applies Applying All After As At Attack Attacks Adds Also Additionally Before Bonus By Both Basic Cannot Can Cast Chance Consumes Converts Costs Causes Cooldown Damage Deal Deals Dealing Does Do Each Effect Effects Every For From Gain Gains Grants Gives Has Have Heals Heal Hit Hits If In Increase Increases Increasing Immediately Inflicts Is It Its Lasts May Max Maximum Must Next No Not Note On Once Only Or Otherwise Passive Powerful Reduce Reduces Reducing Remove Removes Restores Recover Recovers Requires Returns Reflects Regenerates Self Skill Skills Stacks Stacking Target Targets The Their Then They This That These Those To Up Use Uses When While With Will You Your Always During Unleash Unleashes Strike Strikes Inflict Summon Summons Charge Channel Channels Draw Draws Harness Send Attacking Slashes Striking Enemies Enemy Allies All Other Activates Applies Applies Upon Doubles Take Takes Time Using Based Outgoing Incoming Physical Magical Magic True Hybrid Critical Crit".split())
stats.update({'Haste':'velocidade (Haste)','Healing Power':'poder de cura','Magical Resistance':'resistência mágica','Magic Resistance':'resistência mágica','Healing Received':'cura recebida','Outgoing Healing':'cura realizada','Hit':'acerto','Crit':'crítico','Crit Rate':'chance de crítico','Attack Speed':'velocidade de ataque','Mana Regeneration':'regeneração de mana','Max HP':'HP máximo','Maximum HP':'HP máximo','Max Mana':'mana máxima','Physical Resistance':'resistência física','Evasion':'esquiva','Critical Strike':'acerto crítico','Critical Hit Chance':'chance de crítico'})
starts.update("Absorb Absorbs Rapidly Let Freeze Creates Create Transforms Transform Slows Opens Unleashing Focus Become Becomes Deliver Fire Fires Make Makes Casts Steal Steals Strike Punch Throw Throws Shoot Shoots Summoning Blast Quickly Conjure Conjures Consume Upon Enter Leap Rush Dash Stuns Surround Enchant Release Releases Drain Drains Call Place Places Sacrifice Sacrifices Convert Heals Heal Smite Enhance Inflicting Applying Whenever Last Each Launch Launches Harness Harnesses Gain Gaining Unleash Unleashes Harness Shield Raise Instantly Manipulate Turn Take Draw Binds Protect Bind Restore Unlock Unleashed Crush Slam Strike Slice Attack Channel Use Using Slash Debilitate Reflect Remove Summons Explodes Explode Trigger Triggers Double Burst Enemies While Grants Grant Allows Does Reduce Not Empower Empowers Only Additional Now Instead Push Pull Wield".split())
names=re.compile(r"\b[A-Z][A-Za-z0-9'’\-]*(?: (?:of the |of |the |and |in |to |on |for |a )?[A-Z][A-Za-z0-9'’\-]*)*")
reserved=re.compile(r"<[^>]+>|\b(?:spirit power|debuffs?|buffs?|auras?|decay|taunt|stun|HoTs?|DoTs?|HP|MP|AoE|DPS|CC|haste)\b",re.I)
effect_context=re.compile(r"(?:appl(?:y|ies|ying)|inflict(?:s|ing)?|grant(?:s|ing)?|gain(?:s|ing)?|consume(?:s|ing)?|stacks? of|affected by|under the effect of|triggers?|removes?|activates?)\s+(?:an? )?$",re.I)
def term(s):
 return {'spirit power':'Spirit Power','hot':'HoT (Cura)','hots':'HoTs (Cura)','dot':'DoT (Dano contínuo)','dots':'DoTs (Dano contínuo)','haste':'velocidade (Haste)'}.get(s.lower(),stats.get(s,s))
known.update({'A basic attack, taught to all adventures. When attacking undead you gain spirit power. Lasts 7 seconds if not restacked and stacks to 200.': 'Um ataque básico ensinado a todos os aventureiros. Ao atacar Undead, você ganha Spirit Power. Dura 7 segundos se você não ganhar outro acúmulo. Acumula até 200 vezes.', 'Magical Resistance increased by 35%. While facing Chaos monsters, Engima applies Absolute Chaos, increasing all stats by 13%, preventing Courageous from applying, and causing your other random effects to always apply.': 'Aumenta a resistência mágica em 35%. Contra monstros do tipo Chaos, Enigma aplica Absolute Chaos, que aumenta todos os atributos em 13%, impede a aplicação de Courageous e garante a ativação dos seus outros efeitos aleatórios.', 'A very powerful spirit attack, damage enhanced by spirit power. Deals 150% more damage against Undead.': 'Um ataque espiritual muito poderoso. O dano aumenta com Spirit Power. Causa 150% a mais de dano contra Undead.', "The Undead Slayer's ultimate attack. Requires at least 20 Spirit Power to use and deals more damage with more stacks of Spirit Power. Consumes all Spirit Power when used.": 'O ataque supremo de Undead Slayer. Exige pelo menos 20 acúmulos de Spirit Power. Quanto mais acúmulos, maior o dano. Consome todo o Spirit Power ao ser usado.', 'Increases haste by 10% to quickly defeat undead enemies.': 'Aumenta sua velocidade (Haste) em 10% para derrotar inimigos do tipo Undead mais rápido.', 'Hit Chance and Crit Chance increased by 10%.': 'Aumenta as chances de acerto e de crítico em 10%.', 'A powerful spirit attack, damage enhanced by spirit power. Deals 150% more damage against Undead. Hits up to 4 targets.': 'Um ataque espiritual poderoso. O dano aumenta com Spirit Power. Causa 150% a mais de dano contra Undead. Atinge até 4 alvos.', 'Incoming Damage reduced by 15%.': 'Reduz o dano que você recebe em 15%.', 'Endurance increased by 25%.': 'Aumenta a resistência em 25%.', 'Heal your self with spirit power. If you have more than 4 stacks of Spirit Power, increases the healing amount up to 4 times at 64 stacks.': 'Use Spirit Power para recuperar vida. Com mais de 4 acúmulos de Spirit Power, a cura aumenta e chega a 4 vezes o valor normal com 64 acúmulos.', 'Create even more Chaos with a massive explosion, applying additional effects based on the active effects that were applied from Enigma.': 'Crie ainda mais caos com uma grande explosão. Os efeitos de Enigma que ainda estiverem ativos determinam quais efeitos adicionais serão aplicados.', 'Anguished -> Atrophy (no alvo): -50% outgoing damage': 'Anguished -> Atrophy (no alvo): -50% de dano causado', 'Delusion -> Ataxia (no alvo): -40% Crit Chance': 'Delusion -> Ataxia (no alvo): -40% de chance de crítico', 'Impasse -> Numbing (no alvo): -40% Haste': 'Impasse -> Numbing (no alvo): -40% de velocidade (Haste)', 'Courageous -> Paragon: -500% Damage Resistance to self': 'Courageous -> Paragon (em você): -500% de resistência a dano', 'Effects last 10 seconds.': 'Os efeitos duram 10 segundos.', 'Use your newfound powers to enchant your weapon with pure Chaos and strike at your foes. If you are not Chaorrupted, you apply Chaos Affliction, increasing your outgoing damage by 1% for 12 seconds, stacks to 30. If you are Chaorrupted, applies Chaos Blight, increasing your outgoing damage by 6% for 12 seconds, stacks to 15.': 'Use seus novos poderes para encantar sua arma com caos puro e atacar seus inimigos. Sem Chaorrupted, você aplica Chaos Affliction, que aumenta o dano que você causa em 1% por 12 segundos, até 30 acúmulos. Com Chaorrupted, você aplica Chaos Blight, que aumenta o dano que você causa em 6% por 12 segundos, até 15 acúmulos.', 'Increases Endurance by 25%': 'Aumenta a resistência em 25%.', 'Rapidly freeze your opponent, dealing massive damage while applying Absolute Zero, stunning them for 3 seconds. Also applies Polar Vortex for 8 seconds, which is used by your other abilities.': 'Congele rapidamente o inimigo, causando muito dano e aplicando Absolute Zero, que o atordoa por 3 segundos. Também aplica Polar Vortex por 8 segundos. Suas outras habilidades usam esse efeito.', 'A basic attack, taught to all adventurers. Deals physical damage based on your Spell Power.': 'Um ataque básico ensinado a todos os aventureiros. Causa dano físico com base no seu poder mágico.', 'Deals damage to your opponent. If Frozen is active, the amount of damage dealt is doubled. If Polar Vortex is active, it is consumed to apply Ice Age, increasing your Crit Chance by 20% for 16 seconds.': 'Causa dano ao inimigo. Se Frozen estiver ativo, o dano dobra. Se Polar Vortex estiver ativo, ele é consumido para aplicar Ice Age, que aumenta sua chance de crítico em 20% por 16 segundos.', 'Does damage and applies Frozen which reduces your opponents Haste and Dodge by 15% for 4 seconds.': 'Causa dano e aplica Frozen, que reduz a velocidade (Haste) e a esquiva do inimigo em 15% por 4 segundos.', 'Absorb the chaotic energy around you to mend your wounds, applying an HoT for 6 seconds. The absorbed energy also has a 50% chance to form a barrier around you, reducing incoming damage by 65% for 8 seconds.': 'Absorva a energia caótica ao seu redor para curar suas feridas, aplicando um HoT (Cura) por 6 segundos. A energia absorvida também tem 50% de chance de criar uma barreira ao seu redor, reduzindo o dano que você recebe em 65% por 8 segundos.', 'INT and Haste increased by 15%.': 'Aumenta INT e velocidade (Haste) em 15%.', 'Grants a rare chance to completely fill your spirit power.': 'Concede uma pequena chance de recuperar todo o seu Spirit Power.', 'Conjures frozen tears from the most powerful cryomancers, applying an HoT for 14 seconds. If Polar Vortex is active, it is consumed to apply Frozen Defense, reducing your incoming damage by 30% and increasing your Healing Power by 100% for 16 seconds.': 'Conjura lágrimas congeladas dos criomantes mais poderosos e aplica um HoT (Cura) por 14 segundos. Se Polar Vortex estiver ativo, ele é consumido para aplicar Frozen Defense, que reduz o dano recebido em 30% e aumenta seu poder de cura em 100% por 16 segundos.', "Let the Chaorruption take over and render your physical form. Deals damage and applies Chaorrupted, increasing your Crit Chance and Hit Chance by 10% while removing all of your skills' area of effect for 15 seconds.": 'Deixe Chaorruption assumir o controle e transformar seu corpo. Causa dano e aplica Chaorrupted. Suas chances de crítico e de acerto aumentam em 10%, mas suas habilidades perdem o efeito em área por 15 segundos.', 'Chaos, the power within, consumes you, boosting your Outgoing Damage by 10%!': 'O caos dentro de você consome seu corpo e aumenta o dano que você causa em 10%!'})

def mask(line):
 line=re.sub(r'(?i)\barea[- ]of[- ]effect\b','AoE',line)
 line=re.sub(r'(?i)^Deals? an? AoE attack\b','Attacks in an area',line)
 line=re.sub(r'(?i)\baoe\s+(attack|skill|ability|burst|damage)\b',r'\1 AoE',line)
 line=re.sub(r'(?i)\baoe\b','AoE',line)
 line=re.sub(r'\b(?:Crit|Critical) and Hit Chance\b','Crit Chance and Hit Chance',line)
 line=re.sub(r'\bHit and (?:Crit|Critical) Chance\b','Hit Chance and Crit Chance',line)
 for a,b in [('outgoing damage','damage dealt'),('incoming damage','damage received'),('their damage taken','the damage they receive'),('damage taken','damage received'),('stacks to','stacks up to')]:line=line.replace(a,b)
 spans=[]
 def add(a,b,t):
  if not any(x<b and y>a for x,y,_ in spans):spans.append((a,b,t))
 for m in re.finditer(r'<[^>]+>|\b(?:spirit power|AoE)\b',line,re.I):add(*m.span(),term(m.group()))
 for m in names.finditer(line):
  a,b=m.span()
  prefix=line[:a].rstrip()
  first=not prefix or prefix[-1] in '.!?:'
  contextual=effect_context.search(line[:a])
  if not contextual and not line[b:].startswith(':') and line[a:b].split(' and ')[0] not in stats:
   while a<b and line[a:b].split()[0] in starts and line[a:b] not in stats:
    a+=len(line[a:b].split()[0])+1
    while a<b and line[a:b].split()[0] in ('a','and','for','the','of','to','in','on'):a+=len(line[a:b].split()[0])+1
  if a>=b:continue
  phrase=line[a:b]
  if first and a==m.start() and ' ' not in phrase and not phrase.isupper() and phrase not in stats and not reserved.fullmatch(phrase) and not re.match(r"(?i)\s*(?:[:→]|->|is |will |can |stacks|increases|decreases|lasts|reduces|grants|applies|deals|prevents|causes|makes|heals|gives|provides|boosts|has |cannot )",line[b:]):continue
  if phrase in stats:add(a,b,stats[phrase])
  elif phrase in ('Crit Chance and Hit Chance','Hit Chance and Crit Chance'):
   add(a,b,'chance de crítico e de acerto')
  elif ' and ' in phrase and phrase!='Sword and Shield':
   x,y=phrase.split(' and ',1)
   add(a,a+len(x),term(x));add(b-len(y),b,term(y))
  elif len(phrase)>1:add(a,b,term(phrase))
 for m in reserved.finditer(line):add(*m.span(),term(m.group()))
 tokens=[];result='';last=0
 for a,b,t in sorted(spans):
  result+=line[last:a]+'X'+str(len(tokens))+'X';tokens.append(t);last=b
 return result+line[last:],tokens
engine=None
def predict(lines):
 global engine,enc,dec
 if engine is None:
  import ctranslate2 as ct,sentencepiece as sp
  from model_store import model_folder
  folder=model_folder('enpt')
  enc=sp.SentencePieceProcessor(model_file=str(folder/'source.spm'))
  dec=sp.SentencePieceProcessor(model_file=str(folder/'target.spm'))
  engine=ct.Translator(str(folder),device='cpu',compute_type='int8',intra_threads=3,inter_threads=1)
 data=[enc.encode(x,out_type=str)+['</s>'] for x in lines]
 return [dec.decode(r.hypotheses[0]) for r in engine.translate_batch(data,beam_size=1,max_decoding_length=420,repetition_penalty=1.04)]
known.update({"A wave of psychic fire engulfs up to 3 foes dealing moderate damage and applies either Mental Burn or Psychic Burn. Mental Burn deals less damage per tick but lasts 12 seconds. Psychic Burn deals more damage per tick but only lasts 6 seconds. They don't stack but you can have both applied on an enemy at once.": 'Uma onda de fogo psíquico envolve até 3 inimigos, causa dano moderado e aplica Mental Burn ou Psychic Burn. Mental Burn causa menos dano por intervalo, mas dura 12 segundos. Psychic Burn causa mais dano por intervalo, mas dura apenas 6 segundos. Nenhum dos efeitos acumula, mas ambos podem afetar o mesmo inimigo ao mesmo tempo.', 'Increase Crit by 8%': 'Aumenta sua chance de crítico em 8%.', 'A powerful psychic burst AoE which will hit up to 2 foes. Applies Mental Weakness, reducing their damage by 40% for 5 seconds.': 'Uma poderosa explosão psíquica em área atinge até 2 inimigos. Aplica Mental Weakness aos inimigos atingidos, reduzindo em 40% o dano que eles causam por 5 segundos.', 'A basic attack, taught to all adventurers. Damage dealt is based on your weapon damage.': 'Um ataque básico ensinado a todos os aventureiros. O dano depende do dano da sua arma.', 'Small chance to greatly increase the power of an aoe ability.': 'Você tem uma pequena chance de aumentar muito o poder de uma habilidade em área.', 'Attack your target and defend yourself, reducing the damage you take by 8%, stacking to 4 and lasting 8 seconds.': 'Ataca o alvo e protege você. O dano que você recebe diminui em 8%. Esse efeito acumula até 4 vezes e dura 8 segundos.', 'Using your mind, you reach out and cause pain to your foe... and boy, do they feel it!': 'Use a mente para causar dor ao inimigo... e ele vai sentir!', 'Intellect increased 15%': 'Aumenta sua inteligência em 15%.', "Let the Chaorruption take over and render your physical form. Deals damage and applies Chaorrupted, increasing your Crit Chance and Hit Chance by 10% while removing all of your skills' area of effect for 15 seconds.": 'Deixe Chaorruption assumir o controle e transformar seu corpo. Causa dano ao alvo e aplica Chaorrupted em você. Por 15 segundos, suas chances de crítico e de acerto aumentam em 10%, mas suas habilidades perdem o efeito em área.', 'Convert you and all of your allies’ Legendary Stacks to incredible amounts of healing, giving them an HoT for 6 seconds based on the number of stacks they have.': 'Converte os acúmulos de Legendary de você e de seus aliados em uma grande quantidade de cura. Seus aliados recebem um HoT (Cura) por 6 segundos, proporcional aos acúmulos de cada um.', 'The power of a true hero invigorates you and your allies when you use Legacy Crater, increasing your Strength, Intellect, and Luck by 40% for 6 seconds.': 'Ao usar Legacy Crater, você e seus aliados ganham 40% de força, inteligência e sorte por 6 segundos.', 'Inspire your allies, healing you and up to 6 allies for a small amount and increasing Hit Chance by 10% and Damage by 25% for 12 seconds. You grant them all a stack of Legendary, increasing their Crit Damage by 5%, stacking to 8 and lasting 15 seconds.': 'Inspire sua equipe. Você e até 6 aliados recuperam um pouco de vida e ganham 10% de chance de acerto e 25% de dano por 12 segundos. Cada aliado recebe um acúmulo de Legendary, que aumenta o dano crítico dele em 5%. O efeito acumula até 8 vezes e dura 15 segundos.', 'Heals you and up to 6 allies while placing 1 of 5 random buffs on them.The heal is twice as strong if another player is selected. If an enemy is selected, you will be healed for twice the amount.': 'Cura você e até 6 aliados e aplica a eles 1 de 5 buffs aleatórios. Se selecionar outro jogador, a cura dobra. Se selecionar um inimigo, você recebe o dobro de cura.', 'Strike your opponent and cripple them, decreasing their Crit Chance, Damage, and Haste by 15% for 15 seconds. All allies who strike them during this time gain extra mana.': 'Ataca o inimigo e reduz em 15% a chance de crítico, o dano causado e a velocidade (Haste) dele por 15 segundos. Os aliados que atingirem esse inimigo durante o efeito ganham mana extra.', 'Reduces all damage taken by 15%.': 'Reduz em 15% todo o dano que você recebe.', 'Increases Damage and Haste by 15%': 'Aumenta em 15% o dano que você causa e sua velocidade (Haste).', 'Deals solid psychic damage to up to 3 targets and increases your haste and crit chance by 30% for 10 seconds.': 'Causa dano psíquico considerável a até 3 inimigos. Aumenta sua velocidade (Haste) e sua chance de crítico em 30% por 10 segundos.'})
def explicit_scope(line, hostile):
 # Resolve possessives per sentence. An enemy-targeted skill can also affect the caster.
 def clause(m):
  s=m[0]
  source=s.lower()
  who='allies' if re.search(r'\b(?:allies|friends|friendly targets)\b',source) else 'enemies' if re.search(r'\b(?:foes|enemies|opponents|hostile targets|targets)\b',source) else 'target' if hostile or re.search(r'\b(?:target|enemy|foe|opponent)\b',source) else None
  if who and not re.search(r'\b(?:allies|ally)\b.*\b(?:enemy|enemies|target)\b|\b(?:enemy|enemies|target)\b.*\b(?:allies|ally)\b',source):
   s=re.sub(r"\btheir\b",{"allies":"your allies'","enemies":"the enemies'","target":"the target's"}[who],s,flags=re.I)
  s=re.sub(r"\bon (?:your )?self\b","on yourself",s,flags=re.I)
  s=re.sub(r"\bto (?:your )?self\b","to yourself",s,flags=re.I)
  return s
 return re.sub(r'[^.!?\n]+',clause,line)
def area_and_targets(v):
 v=re.sub(r'\b(?:aoe|área de efeito)\b','em área',v,flags=re.I)
 v=re.sub(r'\bem área (ataque|explosão|habilidade|efeito|dano)\b',r'\1 em área',v,flags=re.I)
 v=re.sub(r'\bem área em área\b','em área',v)
 v=v.replace('dano de em área','dano em área').replace('habilidade de em área','habilidade em área')
 return v

known.update({"Swing your poleaxe at your target, dealing unavoidable damage that can't crit. If Enrage is active, has a 25% chance to stun your target for 1 second.": 'Golpeia o alvo com sua alabarda. O golpe sempre acerta, mas não pode causar dano crítico. Se Enrage estiver ativo, você tem 25% de chance de atordoar o alvo por 1 segundo.', 'Reduces damage taken by 15%': 'Reduz em 15% o dano que você recebe.', "Depress your foe with a wintry blast, dealing unavoidable damage that can't crit and applying Winter's Depress, reducing your target's  Haste by 20% for 10 seconds, stacks to 4.": "Atinge o inimigo com uma rajada de inverno. O golpe sempre acerta, mas não pode causar dano crítico. Aplica Winter's Depress ao alvo, reduzindo a velocidade (Haste) dele em 20% por 10 segundos. Acumula até 4 vezes.", 'Your opponent cannot resist your influence. Applies Madness to your target, reducing Crit Chance and Dodge by 10% + 0.8% per stack for 10 seconds, stacks to 50.': 'O inimigo não consegue resistir à sua influência. Aplica Madness ao alvo por 10 segundos, reduzindo a chance de crítico e a esquiva dele em 10%, mais 0.8% por acúmulo. Acumula até 50 vezes.', 'Equip a potion or scroll from your inventory to use it here.': 'Equipe uma poção ou um pergaminho do inventário para usá-lo aqui.', 'Endurance increased by 30% and Damage Resistance increased by 15%.': 'Aumenta sua resistência (END) em 30% e sua resistência a dano em 15%.', "Manifest Tentacles from the Depths. If you have at least 5 Feeding stacks, they're consumed to apply Frenzied Feast, increasing Crit Damage and the damage of Tentacle Slam by 100%, and causing Nightmare Gaze to apply an additional stack of Madness. Lasts 5 seconds and stacks to 2. If you don't have Frenzied Feast, applies Bottom Feeder, doubling the number of Feeding stacks you gain and reducing Crit Damage by 200% for 3 seconds.": 'Manifesta em você os tentáculos das profundezas. Se você tiver pelo menos 5 acúmulos de Feeding, eles serão consumidos para ativar Frenzied Feast. Esse efeito aumenta seu dano crítico e o dano de Tentacle Slam em 100% e faz Nightmare Gaze aplicar um acúmulo extra de Madness. Dura 5 segundos e acumula até 2 vezes. Sem Frenzied Feast, você recebe Bottom Feeder, que dobra os acúmulos de Feeding que você ganha e reduz seu dano crítico em 200% por 3 segundos.', "Your allies are on the nice list, that means presents! Applies Frostval Gifts to you and your allies, a 10 second HoT. If you're Enraged, applies Frozen Beard to yourself instead of Frostval Gifts, increasing Damage Resistance by 30% for 10 seconds.": 'Seus aliados merecem presentes! Aplica Frostval Gifts a você e aos aliados, concedendo um HoT (Cura) por 10 segundos. Se Enraged estiver ativo, você recebe Frozen Beard em vez de Frostval Gifts. Sua resistência a dano aumenta em 30% por 10 segundos.', 'Increases haste by 50%': 'Aumenta sua velocidade (Haste) em 50%.', 'Haste and Crit Chance increased by 25%.': 'Aumenta sua velocidade (Haste) e sua chance de crítico em 25%.', 'Cast a wintry spell, restoring 20 mana for yourself and applying Silver Thaw, Silver Maw, and Silver Jaw to you and your allies. Silver Thaw reduces mana costs by 15%, Silver Maw increases Crit Chance by 10%, and Silver Jaw increases Crit Damage by 30%. Effects last 10 seconds and stack to 4.': 'Lança um feitiço de inverno que recupera 20 de mana para você e aplica Silver Thaw, Silver Maw e Silver Jaw a você e aos aliados. Silver Thaw reduz o custo de mana em 15%, Silver Maw aumenta a chance de crítico em 10% e Silver Jaw aumenta o dano crítico em 30%. Os efeitos duram 10 segundos e acumulam até 4 vezes.', 'Mana Costs reduced by 20% and Hit Chance, Outgoing Magic Damage, and Healing Power increased by 10%.': 'Reduz seu custo de mana em 20% e aumenta sua chance de acerto, seu dano mágico e seu poder de cura em 10%.', "Call upon the God of the Depths, dealing unavoidable critical damage and applying effects based on your target's Madness stacks:": 'Invoca o Deus das Profundezas. O ataque sempre acerta e causa dano crítico. Os efeitos aplicados ao alvo dependem dos acúmulos de Madness nele:', '5 - You Cannot Resist, reducing Physical and Magical Resistance by 25%': '5 - You Cannot Resist reduz as resistências física e mágica do alvo em 25%.', '20 - Come Join, reducing Outgoing Damage and Haste by 50%': '20 - Come Join reduz o dano causado e a velocidade (Haste) do alvo em 50%.', '50 - Endless Nightmare, a DoT and reducing Hit Chance by 100%': '50 - Endless Nightmare aplica um DoT (Dano contínuo) ao alvo e reduz a chance de acerto dele em 100%.', 'Effects last 15 seconds.': 'Os efeitos duram 15 segundos.', "The King's blade, its magical properties allow it to store and unleash energy. Damage dealt is based on Spell Power and Energy Infusion.": 'A magia da espada do rei permite armazenar e liberar energia. O dano depende do seu poder mágico e de Energy Infusion.', 'Crit Chance increased by 25%. At 10 stacks of Feeding, applies Symbiogenesis, causing your next Frenzied Feast to share Writhe with your allies for 10 seconds.': 'Aumenta sua chance de crítico em 25%. Com 10 acúmulos de Feeding, você recebe Symbiogenesis. Seu próximo uso de Frenzied Feast compartilha Writhe com os aliados por 10 segundos.', 'Send forth a Tidal Wave that crashes into your target, dealing critical damage and applying Red Tide, reducing Damage Resistance by 10% + 1% per stack of Madness on them for 10 seconds.': 'Lança uma onda contra o alvo, causando dano crítico e aplicando Red Tide. Por 10 segundos, a resistência a dano do alvo diminui em 10%, mais 1% por acúmulo de Madness nele.', "The mace that liberated the weak from their oppressors. Deals damage based on your Spell Power and applies Censure, reducing your target's Damage Resistance, Crit Chance, and Dodge by 20% for 10 seconds.": 'A maça que libertou os fracos de seus opressores. Causa dano com base no seu poder mágico e aplica Censure ao alvo, reduzindo a resistência a dano, a chance de crítico e a esquiva dele em 20% por 10 segundos.', "While Royal Resolve is active, applies Overthrown, reducing your target's outgoing damage by 8% for 10 seconds, stacks to 4.": 'Enquanto Royal Resolve estiver ativo, aplica Overthrown ao alvo. O dano que ele causa diminui em 8% por 10 segundos. Acumula até 4 vezes.', 'Channel a bolt of electricity through your sword, leaving behind Residual Energy which stacks to 8 and lasts 10 seconds.': 'Canaliza uma descarga elétrica pela espada e gera Residual Energy. Esse efeito acumula até 8 vezes e dura 10 segundos.', 'Create a damage nullifying barrier, guarding against most forms of damage for 2 seconds and applying Focus for 4 seconds, which forces your target to attack only you for the duration. These effects can not occur again until CORVAK! is used. Also applies Royal Resolve, increasing your Damage Resistance by 50% while healing you over time for 6 seconds.': 'Cria uma barreira que protege você da maioria dos tipos de dano por 2 segundos. Aplica Focus ao alvo por 4 segundos, obrigando-o a atacar apenas você. Esses efeitos só podem voltar a ocorrer após o uso de CORVAK! Também aplica Royal Resolve em você, aumentando sua resistência a dano em 50% e recuperando sua vida gradualmente por 6 segundos.', 'Intellect and Hit Chance increased by 20%.': 'Aumenta sua inteligência e sua chance de acerto em 20%.', "Your foes are on the naughty list, that means a beating! Deals unavoidable damage that can't crit and applies Enrage for 5 seconds, increasing your outgoing damage by 50% and removing Frostval Gifts from yourself.": 'Seus inimigos merecem uma surra! O golpe sempre acerta, mas não pode causar dano crítico. Aplica Enrage em você por 5 segundos, aumentando o dano que você causa em 50% e removendo Frostval Gifts de você.', 'Endurance increased by 200% and Physical Resistance increased by 20%.': 'Aumenta sua resistência (END) em 200% e sua resistência física em 20%.', 'Summon a tentacle that slams down on your target. Applies Feeding, an HoT that increases your Damage Resistance by 5% for 10 seconds, stacks to 10. While you have 5 stacks of Feeding, gain Writhe, increasing Physical Resistance, Magical Resistance, and Healing Power by 25%.': 'Invoca um tentáculo que golpeia o alvo. Você recebe Feeding, um HoT (Cura) que aumenta sua resistência a dano em 5% por 10 segundos e acumula até 10 vezes. Com 5 acúmulos de Feeding, você ganha Writhe, que aumenta suas resistências física e mágica e seu poder de cura em 25%.', 'Increases Strength by 20%': 'Aumenta sua força em 20%.', 'Call upon your dragon to unleash a powerful energy blast, dealing unavoidable critical damage based on your missing mana and refilling it. The blast Infuses all Residual Energy into your Dragon Sword for 20 seconds, increasing its damage based on the number of stacks and replacing any stacks that are currently Infused.': 'Invoca seu dragão para liberar uma explosão de energia que sempre acerta e causa dano crítico. O dano depende da mana que falta para completar sua barra. A explosão recupera toda a sua mana e transfere todos os acúmulos de Residual Energy para Dragon Sword por 20 segundos, substituindo os anteriores. Quanto mais acúmulos, maior o dano da espada.'})
stats.update({'Crit':'chance de crítico','Crit Dmg':'dano crítico','Critical Hit':'acerto crítico','Resist':'resistência','Resistance':'resistência','Physical Resist':'resistência física','Magic Resist':'resistência mágica','Magical Resist':'resistência mágica','Damage Resist':'resistência a dano','All Resist':'resistência a todos os tipos de dano','Physical and Magical Resistance':'resistências física e mágica','Physical and Magical Resist':'resistências física e mágica','Physical and Magic Resist':'resistências física e mágica','Magical and Physical Resistance':'resistências mágica e física','Crit Resistance':'resistência a críticos','Crit Resist':'resistência a críticos','Endurance':'resistência (END)'})
starts.update('Manifest Manifests Manifesting Infuse Infuses Infused Imbue Imbues Consume Conjure Conjures Invoke Invokes Unleash Unleashes Empower Empowers Trigger Triggers Enchant Enchants Release Releases Harness Wield Drain Drains Strike Gather Focuses Draws Create Creates Surrounds Generate Generates Sacrifice Sacrifices Transform Transforms Grants Attack Exploit Siphon Send Call Calls'.split())
stat_terms={x.casefold():v for x,v in stats.items()}
def stat_list(text):
 text=re.sub(r'(?i)\b(physical and (?:magical|magic)) resist(?:ance)?\b','Physical and Magical Resistance',text)
 if text.lower() in stat_terms:return stat_terms[text.lower()]
 seq=re.split(r',\s*(?:and\s+)?|\s+and\s+',text,flags=re.I)
 if not all(x.lower() in stat_terms for x in seq):return None
 pt=[stat_terms[x.lower()] for x in seq]
 return ', '.join(pt[:-1])+' e '+pt[-1]
def rule(text):
 text=re.sub(r'\s+',' ',text.strip())
 if text in known:return known[text]
 m=re.fullmatch(r"Applies (.+?), (reducing|increasing) (your target's|the target's|your opponent's|your) (.+?) by (\d+%)(?: for (\d+) seconds?)?\.?",text,re.I)
 if m and stat_list(m[4]):
  actor='em você' if m[3].lower()=='your' else 'no alvo'
  verb='reduz' if m[2].lower()=='reducing' else 'aumenta'
  return f'Aplica {m[1]} {actor} e {verb} em {m[5]} {stat_list(m[4])}'+(f' por {m[6]} segundos' if m[6] else '')+'.'
 if text=="Deals unavoidable damage that can't crit.":return 'O golpe sempre acerta, mas não pode causar dano crítico.'
 if text=='Deals damage based on your missing mana.':return 'Causa dano com base na quantidade de mana que falta para completar sua barra.'
 m=re.fullmatch(r"(?:(Increases?|Raises?|Boosts?|Reduces?|Decreases?|Lowers?) )?(?:(your|the target's|your target's|the enemy's|your opponent's) )?([a-zA-Z, ]+?) (?:(increased|reduced|decreased) )?(?:by )?(\d+(?:\.\d+)?%)(?: for (\d+) seconds?)?\.?",text,re.I)
 if m and (m[1] or m[4]):
  stat=stat_list(m[3])
  if stat:
   verb='Reduz' if (m[1] or m[4]).lower().startswith(('reduc','decreas','lower')) else 'Aumenta'
   target=m[2] and m[2].lower()!='your'
   gender='as' if stat.startswith('resistências') else 'o' if stat.split()[0] in ('dano','poder','crítico','custo','acerto') else 'a'
   owner={'o':'seu','a':'sua','as':'suas'}[gender]
   subject=f'{gender} {stat} do alvo' if target else f'{owner} {stat}'
   return f'{verb} em {m[5]} {subject}'+(f' por {m[6]} segundos' if m[6] else '')+'.'
 m=re.fullmatch(r'(\d+)\s*[-–]\s*(.+?), reducing (.+?) by (\d+%)\.?',text,re.I)
 if m and stat_list(m[3]):return f'{m[1]} - {m[2]} reduz {stat_list(m[3])} do alvo em {m[4]}.'
 m=re.fullmatch(r'(?:Manifest|Manifests) (.+?)(?: on (yourself|the target|your target))?\.?',text)
 if m and re.fullmatch(r"[A-Z][\w'’-]*(?: (?:of |the |of the )?[A-Z][\w'’-]*)*",m[1]):
  return 'Manifesta '+m[1]+(' no alvo.' if m[2] and m[2]!='yourself' else ' em você.')
 m=re.fullmatch(r'(?:Infuse|Infuses) all (.+?) into (?:your )?(.+?)(?: for (\d+) seconds?)?\.?',text)
 if m:return f'Transfere todos os acúmulos de {m[1]} para {m[2]}'+(f' por {m[3]} segundos' if m[3] else '')+'.'
 return None
def combat_language(line):
 for pattern,rep in [
  (r"\b(?:can(?:not|'t)|can not) crit\b","cannot deal critical damage"),
  (r'\balways crits?\b','always deals critical damage'),
  (r'\bmissing mana\b','mana needed to reach full mana'),
  (r'\bmissing health\b','health needed to reach full health'),
  (r'\bInfuses all\b','transfers all'),(r'\bInfuse all\b','Transfer all'),
  (r'\bManifest (?=[A-Z])','Summon '),(r'\bCall upon\b','Summon'),
  (r'\b([Pp]hysical and [Mm]agical) [Rr]esist(?:ance)?\b','Physical Resistance and Magical Resistance'),
  (r'\bcrit(?:ical)? dmg\b','Crit Damage'),(r'\bcrit chance\b','Crit Chance'),
  (r'\bresist\b(?=\s+(?:by|increased|reduced|decreased))','Resistance')]:
  line=re.sub(pattern,rep,line)
 return line
def finish_combat(v):
 v=re.sub(r'\bcrit\b','crítico',v,flags=re.I)
 v=re.sub(r'(?<!You Cannot )\bResist\b','resistência',v)
 v=re.sub(r'\b([A-Z][a-zA-Z]+) acúmulos\b',r'acúmulos de \1',v)
 v=re.sub(r'\bInfuses all\b','transfere todos os acúmulos de',v,flags=re.I)
 for a,b in [('sua mana necessária para alcançar a mana completa','quanta mana falta para completar sua barra'),('resistência o dano','resistência a dano'),('mana desaparecida','mana que falta'),('mana perdida','mana que falta'),('dano crítico inevitável','dano crítico que sempre acerta'),('danos críticos inevitáveis','dano crítico que sempre acerta'),('Ligue para o ','Invoque o '),('Ligue para a ','Invoque a '),('Manifest ','Manifesta '),('resistência resistência','resistência'),('crítico Chance','chance de crítico'),('crítico Damage','dano crítico'),('pode crítico','pode causar dano crítico')]:v=v.replace(a,b)
 return v


# Skill descriptions only. Match complete, reviewed passages before parsing mechanics.
_skill_text = {"Command your companion to attack the source of your target's vision, even if they have no eyes. Applies Eye Injury, reducing your target's Hit Chance by 15% and applying a DoT for 6 seconds.\n\nFollow Up: Applies Eye Gouge, reducing your target's Hit Chance by 25% and applying a stronger DoT for 6 seconds.": 'Ordena ao seu companheiro que ataque os olhos do alvo, mesmo que ele não tenha olhos. Aplica Eye Injury ao alvo, reduzindo a chance de acerto dele em 15% e causando DoT (Dano contínuo) por 6 segundos.\n\nFollow Up: Aplica Eye Gouge ao alvo, reduzindo a chance de acerto dele em 25% e causando um DoT (Dano contínuo) mais forte por 6 segundos.', 'Create even more Chaos with a massive explosion, applying additional effects based on the active effects that were applied from Enigma. \n\nAnguished -> Atrophy: -50% outgoing damage\nDelusion -> Ataxia: -40% Crit Chance\nImpasse -> Numbing: -40% Haste\nCourageous -> Paragon: -500% Damage Resistance to self\n\nEffects last 10 seconds.': 'Provoca uma enorme explosão de caos. Os efeitos adicionais dependem dos efeitos de Enigma que ainda estão ativos.\n\nAnguished → Atrophy: -50% de dano causado pelo alvo\nDelusion → Ataxia: -40% de chance de crítico do alvo\nImpasse → Numbing: -40% de velocidade (Haste) do alvo\nCourageous → Paragon: -500% de resistência a dano em você\n\nOs efeitos duram 10 segundos.', 'Snip away at your foe by attacking quickly, applying two separate Damage over Time effects. Both last 6 seconds and stack to 4.': 'Ataca o inimigo com vários cortes rápidos e aplica dois efeitos distintos de DoT (Dano contínuo). Cada um dura 6 segundos e acumula até 4 vezes.', 'Unleash the twisted power of the Abyss onto your opponents. You enter your natural Fiendish state, granting you 25% Haste for 6 seconds while your foes are Consumed by the Abyss, lowering their Dodge by 25% for 6 seconds.': 'Libera o poder sombrio do Abismo contra os inimigos. Você assume sua forma natural, Fiendish, e ganha 25% de velocidade (Haste) por 6 segundos. O efeito Consumed by the Abyss reduz a esquiva dos inimigos em 25% por 6 segundos.', 'Starting at rank 1, upon performing a Follow Up you pet your companion, Uplifting them which increases your outgoing physical damage by 5% for 8 seconds, stacks to 8. At rank 10, increases your Crit Chance by 10%.': 'A partir do rank 1, sempre que executa um Follow Up, você faz carinho no seu companheiro. Isso ativa Uplifting e aumenta o dano físico que você causa em 5% por 8 segundos. Acumula até 8 vezes. No rank 10, sua chance de crítico aumenta em 10%.', 'Tap into your vampiric strength, temporarily empowering yourself. Applies Blood Boon, increasing your Crit Chance and Haste by 30% for 12 seconds. While empowered, all non lifesteal healing you receive is negated.': 'Desperta sua força vampírica e aplica Blood Boon em você. Sua chance de crítico e sua velocidade (Haste) aumentam em 30% por 12 segundos. Enquanto o efeito estiver ativo, você só pode recuperar vida por meio de roubo de vida.', "Bite into your target, inflicting a devastating wound. Deals increased damage the lower your HP is and heals you for a portion of the damage dealt. Feasting on your target temporarily exposes you, reducing your Dodge by 100%. Also applies Blood Loss, reducing your target's Haste by 30% while inflicting a DoT that increases the lower your HP is. While your target suffers from Blood Loss, all non lifesteal healing they receive is negated. All effects last 1 second. Can't miss.": 'Morde o alvo e abre uma ferida grave. Quanto menor o seu HP, maior o dano. Você recupera parte do dano causado como HP, mas fica vulnerável e perde 100% de esquiva. O alvo recebe Blood Loss, que reduz a velocidade (Haste) dele em 30% e causa DoT (Dano contínuo). Quanto menor o seu HP, maior esse dano. Durante Blood Loss, o alvo só pode se curar por roubo de vida. Todos os efeitos duram 1 segundo. O golpe sempre acerta.', 'Crit Chance and Dodge increased by 10%.': 'Aumenta sua chance de crítico e sua esquiva em 10%.', 'Gouge your target with your claws. Deals increased damage the lower your HP is.': 'Rasga o alvo com as garras. Quanto menor o seu HP, maior o dano causado.', 'Chaos is the unpredictable power shrouded in mystery. Deals no damage and randomly applies up to 4 effects. \n\nAnguished: +50% damage taken (40%)\nDelusion: -40% Hit Chance (40%)\nImpasse: -40% Dodge (40%)\nCourageous: -40% Outgoing Damage to self (8%)\n\nEffects last 10 seconds.': 'O caos é um poder misterioso e imprevisível. Não causa dano. Aplica aleatoriamente até 4 efeitos.\n\nAnguished: o alvo recebe 50% mais dano (40%)\nDelusion: -40% de chance de acerto do alvo (40%)\nImpasse: -40% de esquiva do alvo (40%)\nCourageous: -40% no dano que você causa (8%)\n\nOs efeitos duram 10 segundos.', 'Your hunt for blood is insatiable. Deals damage and applies Bloodlust, increasing your Crit Damage by 20% for 10 seconds, stacks to 5. Costs 20% of your max HP.': 'Sua sede de sangue é insaciável. Causa dano ao alvo e aplica Bloodlust em você, aumentando seu dano crítico em 20% por 10 segundos. Acumula até 5 vezes. Custa 20% do seu HP máximo.', 'Strike your opponents and curse them with a Mark of Death, increasing the damage they take by 4% for 12 seconds, stacks to 8.': 'Golpeia os inimigos e os amaldiçoa com Mark of Death. Eles recebem 4% mais dano por 12 segundos. Acumula até 8 vezes.', 'Endurance increased by 25%.': 'Aumenta sua resistência (END) em 25%.', "Call upon the God of the Depths, dealing unavoidable critical damage and applying effects based on your target's Madness stacks:\n\n5 - You Cannot Resist, reducing Physical and Magical Resistance by 25%\n20 - Come Join, reducing Outgoing Damage and Haste by 50%\n50 - Endless Nightmare, a DoT and reducing Hit Chance by 100%\n\nEffects last 15 seconds.": 'Invoca o God of the Depths e causa dano crítico com um golpe que sempre acerta. Os efeitos dependem dos acúmulos de Madness no alvo:\n\n5 - You Cannot Resist reduz as resistências física e mágica do alvo em 25%.\n20 - Come Join reduz em 50% o dano causado e a velocidade (Haste) do alvo.\n50 - Endless Nightmare causa DoT (Dano contínuo) e reduz em 100% a chance de acerto do alvo.\n\nOs efeitos duram 15 segundos.', 'Fire an arrow at your target, signaling your companion to perform an action. \n\nUsing another skill after damaging a target with Signal Arrow will cause your companion to perform a Follow Up, enhancing the effect of that skill.': 'Dispara uma flecha contra o alvo para dar um sinal ao seu companheiro.\n\nDepois de causar dano com Signal Arrow, use outra habilidade para que seu companheiro execute um Follow Up e potencialize o efeito dessa habilidade.', "As a Barber of the highest quality, you don't know when to stop, so give it all you got and hit them where it hurts!... while you still have the mana. Has a higher than average chance to crit.": 'Como todo barbeiro de primeira, você não sabe a hora de parar. Dê tudo de si e acerte onde mais dói... enquanto ainda tiver mana! A chance de crítico deste golpe é maior que a média.', "Your handy dandy barbicide comes to the rescue. Applies Blinded and Sticky to your target. If they are already Blinded and Sticky, they will become Slowed. \nBlinded: -30% Hit Chance\nSticky: -20% Haste\nSlowed: -20% Dodge \nEffects last 10 seconds and don't refresh.": 'Seu fiel desinfetante de barbeiro vem ao resgate! Aplica Blinded e Sticky ao alvo. Se ambos já estiverem ativos, o alvo também recebe Slowed.\nBlinded: -30% de chance de acerto do alvo\nSticky: -20% de velocidade (Haste) do alvo\nSlowed: -20% de esquiva do alvo\nOs efeitos duram 10 segundos e não têm a duração renovada.', 'Your enhanced speed makes you a blur to those around you. Applies Afterimage, increasing your Dodge by 15% for 8 seconds, stacks to 3. Costs 20% of your max HP.': 'Você se move tão rápido que quem está por perto mal consegue enxergar seus movimentos. Aplica Afterimage em você, aumentando sua esquiva em 15% por 8 segundos. Acumula até 3 vezes. Custa 20% do seu HP máximo.', "Your abyssal power sends you and your allies into a Fiendish Frenzy, increasing Crit Damage by 120% for 8 seconds. If you have stacks of Archfiend's Mark, also apply Fiend Leech to yourself, a 2 second HoT that increases in power based on the number of Archfiend's Mark stacks.": "Seu poder abissal concede Fiendish Frenzy a você e aos seus aliados, aumentando o dano crítico de todos em 120% por 8 segundos. Se tiver acúmulos de Archfiend's Mark, você também recebe Fiend Leech, um HoT (Cura) de 2 segundos. Quanto mais acúmulos de Archfiend's Mark você tiver, maior será a cura.", "Bind your opponents to the Abyss. Consumes all stacks of Archfiend's Mark and deals damage based on the amount consumed. Also applies Abyssal Contract for 10 seconds, increasing the physical damage your opponents take by 30%, plus 5% for each stack of Mark of Death they have (up to 70% total).": "Submete os inimigos ao poder do Abismo e consome todos os seus acúmulos de Archfiend's Mark. Quanto mais acúmulos consumir, maior será o dano. Também aplica Abyssal Contract aos inimigos por 10 segundos. Cada inimigo recebe 30% mais dano físico, com um adicional de 5% por acúmulo de Mark of Death nele, até o limite de 70% no total.", 'Increases Endurance by 25%': 'Aumenta sua resistência (END) em 25%.', 'INT and Haste increased by 15%.': 'Aumenta sua inteligência (INT) e sua velocidade (Haste) em 15%.', "The mace that liberated the weak from their oppressors. Deals damage based on your Spell Power and applies Censure, reducing your target's Damage Resistance, Crit Chance, and Dodge by 20% for 10 seconds. \n\nWhile Royal Resolve is active, applies Overthrown, reducing your target's outgoing damage by 8% for 10 seconds, stacks to 4.": 'A maça que libertou os fracos de seus opressores. Causa dano com base no seu poder mágico e aplica Censure ao alvo, reduzindo em 20% a resistência a dano, a chance de crítico e a esquiva dele por 10 segundos.\n\nEnquanto Royal Resolve estiver ativo, também aplica Overthrown ao alvo. O dano que ele causa diminui em 8% por 10 segundos. Acumula até 4 vezes.', 'Outgoing damage and Hit Chance increased by 10%.': 'Aumenta em 10% o dano que você causa e sua chance de acerto.', 'Lash out at your opponent, dealing damage while drawing strength from the Abyss. Applies a stack of ArchFiend’s Mark to yourself, increasing Crit Chance by 5% for 12 seconds, stacks to 8.': 'Canaliza o poder do Abismo e golpeia o inimigo. Você ganha um acúmulo de ArchFiend’s Mark, que aumenta sua chance de crítico em 5% por 12 segundos. Acumula até 8 vezes.', 'Your friends around you are captivated by your charisma and wisdom and are more motivated in combat. Applies Looking Sharp and Encouraged to you and up to 2 allies, which increases Crit Chance by 5%, stacking to 5, and Haste by 10%. Both effects last 10 seconds.': 'Seu carisma e sua sabedoria inspiram seus amigos na batalha. Aplica Looking Sharp e Encouraged em você e em até 2 aliados. Looking Sharp aumenta a chance de crítico em 5% e acumula até 5 vezes. Encouraged aumenta a velocidade (Haste) em 10%. Ambos duram 10 segundos.', "Command your companion to cast a protective ward. Heals you and applies Borrowed Wings, increasing your Dodge by 20% for 6 seconds. \n\nFollow Up: Applies Eye in the Sky, increasing your Dodge by 40% for 6 seconds.\n\nWhen cast out of combat will summon a Grifflet if you don't have a pet equipped.": 'Ordena ao seu companheiro que crie uma proteção mágica. Você recupera vida e recebe Borrowed Wings, que aumenta sua esquiva em 20% por 6 segundos.\n\nFollow Up: Aplica Eye in the Sky em você, aumentando sua esquiva em 40% por 6 segundos.\n\nFora de combate, invoca um Grifflet se você não tiver um pet equipado.', "Command your companion to distract your target by attacking it from a different angle. Applies Misdirection, reducing your target's Damage Resistance by 15% for 10 seconds. Also has a 30% chance to stun your target for 2 seconds.\n\nFollow Up: Applies Distracted, reducing your target's Damage Resistance by 30% for 10 seconds while also stunning them for 2 seconds.": 'Seu companheiro ataca de outro ângulo para distrair o alvo. Aplica Misdirection ao alvo, reduzindo a resistência dele a dano em 15% por 10 segundos. Há também 30% de chance de atordoar o alvo por 2 segundos.\n\nFollow Up: Aplica Distracted ao alvo, reduzindo a resistência dele a dano em 30% por 10 segundos e atordoando-o por 2 segundos.', "You stick a piece of delicious bacon onto your target, causing your companion to becomes fully focused and attack your target voraciously. Applies Treat, increasing your outgoing damage by 20% while reducing your target's dodge by 50% for 14 seconds.\n\nFollow Up: Applies Feast, increasing your outgoing damage by 40% for 14 seconds. Can't miss.": 'Prende um pedaço de bacon no alvo. Seu companheiro se concentra nele e o ataca ferozmente. Aplica Treat por 14 segundos. O dano que você causa aumenta em 20% e a esquiva do alvo diminui em 50%.\n\nFollow Up: Aplica Feast em você, aumentando o dano que você causa em 40% por 14 segundos. O golpe sempre acerta.'}
def _skill_key(s):
 return re.sub(r'\s+',' ',s.replace('’',"'")).strip()
def _shape(s):
 return re.sub(r'\d+(?:\.\d+)?', '#',_skill_key(s))

_skill_catalog={}
_skill_templates={}
for _en,_pt in list(known.items())+list(_skill_text.items()):
 _skill_catalog[_skill_key(_en)]=_pt
 _skill_templates.setdefault(_shape(_en),[]).append((_en,_pt))
def _reviewed(text):
 exact=_skill_catalog.get(_skill_key(text))
 if exact:return exact
 # Adapt a reviewed skill only if changed numbers map unambiguously to the same units.
 number=r'\d+(?:\.\d+)?%?'
 for en,pt in _skill_templates.get(_shape(text),()):
  a,b,c=[re.findall(number,t) for t in (en,text,pt)]
  if not a or len(a)!=len(b) or sorted(a)!=sorted(c) or len(set(a))!=len(a):continue
  mapping=dict(zip(a,b))
  if any(mapping[x]!=y for x,y in zip(a,b)):continue
  return re.sub(number,lambda m:mapping[m[0]],pt)

def _duration(s):
 return ' por '+s+(' segundo' if s=='1' else ' segundos') if s else ''

def _mechanic(s):
 direct=_reviewed(s)
 if direct:return direct
 line=s.strip().rstrip('.').replace('’',"'")
 simple={
  "can't miss":"O golpe sempre acerta.", "cannot miss":"O golpe sempre acerta.",
  "can't crit":"O golpe não pode causar dano crítico.", "always crits":"O golpe sempre causa dano crítico.",
  "can't miss or crit":"O golpe sempre acerta, mas não pode causar dano crítico.",
  "deals damage":"Causa dano ao alvo.", "deals no damage":"Não causa dano.",
  "deals increased damage the lower your hp is":"Quanto menor o seu HP, maior o dano causado.",
  "effects do not stack":"Os efeitos não se acumulam.",
  "effects don't stack":"Os efeitos não se acumulam."
 }
 if line.lower() in simple:return simple[line.lower()]
 m=re.fullmatch(r'(?:Stacks?|Can stack|Stacking)(?: up)? to (\d+)(?: times?)?',line,re.I)
 if m:return f'Acumula até {m[1]} vezes.'
 m=re.fullmatch(r'(?:(All )?Effects? )?Lasts? (?:for )?([\d.]+) seconds?',line,re.I)
 if m:return ('Todos os efeitos duram' if m[1] else 'Os efeitos duram' if line.lower().startswith('effects ') else 'Dura')+_duration(m[2]).replace(' por ',' ')+'.'
 m=re.fullmatch(r'(?:Costs?|Consumes?) (\d+%) of your (?:max(?:imum)? )?(HP|MP|mana)',line,re.I)
 if m:return f'Custa {m[1]} '+('da sua mana máxima.' if m[2].lower()=='mana' else 'do seu '+m[2]+' máximo.')
 m=re.fullmatch(r'(?:Consumes?|Uses?) all stacks of (.+?) and deals damage based on (?:the amount consumed|the number of stacks consumed)',line,re.I)
 if m:return f'Consome todos os acúmulos de {m[1]}. Quanto mais acúmulos consumir, maior será o dano.'
 m=re.fullmatch(r"(?:Lash(?:es)? out at|Strike[s]?|Slash(?:es)? at|Attack[s]?) (?:your|the) (opponents?|targets?|foes?|enem(?:y|ies))(?:,? (?:dealing damage|and deals damage)(?: while drawing (?:strength|power) from the (.+))?)?",line,re.I)
 if m:
  target='os inimigos' if m[1].endswith('s') else 'o alvo'
  if m[2]:return 'Usa o poder '+('do Abismo' if m[2]=='Abyss' else 'de '+m[2])+' para golpear '+target+'.'
  return 'Golpeia '+target+'.'
 m=re.fullmatch(r'Bind[s]? (?:the|your) (opponents?|foes?|targets?|enem(?:y|ies)) (?:to|in) the Abyss',line,re.I)
 if m:return 'Aprisiona '+('os inimigos' if m[1].endswith('s') else 'o alvo')+' no Abismo.'
 # Parse scope from both the recipient and possessive. Do not assign an unstated debuff to self.
 m=re.fullmatch(r"(?:(?:Also )?Appl(?:y|ies)|Grants?|Gains?) (a stack of |one stack of )?(.+?)(?: (?:on|to) (yourself|you|the target|your target|the enemy|your enemy|your opponent|all enemies|your opponents|your allies))?, (increasing|reducing|decreasing|boosting|lowering) (your target's|the target's|your opponent's|your|their|its)?\s?(.+?) (?:by )?(\d+(?:\.\d+)?%)(?: for (\d+(?:\.\d+)?) seconds?)?(?:, (?:stacks?|stacking)(?: up)? to (\d+)(?: times?)?)?",line,re.I)
 if m and not re.search(r'[,;<>]|\b(?:while|and|which|for|to|on)\b',m[2]):
  stat=stat_list(m[6])
  if stat:
   dest=(m[3] or '').lower()
   who=(m[5] or '').lower()
   if not dest:
    if who=='your' or line.lower().startswith('gain'):dest='you'
    elif 'target' in who or 'opponent' in who:dest='the target'
   actor={'yourself':'Você','you':'Você','your allies':'Seus aliados','all enemies':'Todos os inimigos','your opponents':'Os inimigos','your target':'O alvo','the target':'O alvo','the enemy':'O inimigo','your enemy':'O inimigo','your opponent':'O inimigo'}.get(dest)
   if actor and not (m[5] and m[5].lower()=='your' and actor!='Você'):
    plural=actor.endswith('s')
    effect=actor+(' recebem ' if plural else ' recebe ')+('um acúmulo de ' if m[1] else '')+m[2]
    verb='aumenta' if m[4].lower() in ('increasing','boosting') else 'reduz'
    owner='no alvo' if ('target' in who or 'opponent' in who) and actor not in ('O alvo','O inimigo') else ''
    noun='o ' if stat.split()[0] in ('dano','custo','poder') else 'a '
    if stat=='dano recebido':stat='dano que '+('você recebe' if actor=='Você' else 'eles recebem' if plural else 'ele recebe')
    if stat=='dano causado':stat='dano que '+('você causa' if actor=='Você' else 'eles causam' if plural else 'ele causa')
    value=effect+', que '+verb+' em '+m[7]+' '+noun+stat+(' '+owner if owner else '')+_duration(m[8])+'.'
    return value+(f' Acumula até {m[9]} vezes.' if m[9] else '')
 m=re.fullmatch(r"Your (foes|enemies|opponents|target|enemy|opponent) (?:are|is) (Consumed by the Abyss|affected by [A-Z][\w' -]+), (?:reducing|lowering|decreasing) (?:their|its) (.+?) by (\d+%) for (\d+) seconds?",line)
 if m and stat_list(m[3]):
  target='dos inimigos' if m[1].endswith('s') else 'do alvo'
  attr=stat_list(m[3])
  article='o' if attr.split()[0] in ('dano','poder','custo') else 'a'
  return 'O efeito '+m[2].removeprefix('affected by ')+f' reduz {article} {attr} {target} em {m[4]}'+_duration(m[5])+'.'
 m=re.fullmatch(r'(?:Deals?|Inflicts?) (a |an )?(DoT|HoT)(?: (?:on|to) (yourself|the target|your target))? for ([\d.]+) seconds?',line,re.I)
 if m:return 'Aplica '+term(m[2])+(' em você' if m[3]=='yourself' else ' no alvo' if m[3] else '')+_duration(m[4])+'.'
 m=re.fullmatch(r"(?:Consume|Consumes) (all|\d+) stacks? of ([A-Z][\w’' -]+)",line)
 if m:return 'Consome '+('todos os acúmulos' if m[1]=='all' else m[1]+(' acúmulo' if m[1]=='1' else ' acúmulos'))+' de '+m[2]+'.'
 m=re.fullmatch(r'(.+?:\s*)?([+-]\d+(?:\.\d+)?%)\s+([\w ]+?)\s+(?:to|on)\s+(self|yourself|(?:the )?(?:target|enemy|opponent))',line,re.I)
 if m and stat_list(m[3]):return (m[1] or '')+m[2]+' de '+stat_list(m[3])+(' em você' if m[4].lower() in ('self','yourself') else ' no alvo')+('.' if s.endswith('.') else '')
 if 'Applies ' not in line or not re.search(r"Applies .+? (?:on|to) ",line):return rule(s)

def _combat_source(s,skill):
 # Preserve full effect names even when a verb or preposition is part of the name.
 if len(skill)>3 and ' ' in skill and skill in s:
  s=s.replace(skill,'MuSkillName')
 for pattern,meaning in [
  (r"^Lash(?:es)? out (?:at|against) ", "Attack "),
  (r"^Bind[s]? (?:your|the) (opponents?|targets?|enemies|foes?) to the Abyss",r"Imprison your \1 in the abyss"),
  (r"^Bind[s]? (?:your|the) (opponents?|targets?|enemies|foes?)",r"Immobilize your \1"),
  (r'^Tap into ', 'Use '),(r'^Call upon ', 'Summon '),(r'^Unleash ', 'Release '),
  (r'^Brace yourself','Prepare to defend yourself'),(r'^Draw upon ', 'Use '),
  (r'^Strike (?:at )?', 'Attack '),
  (r'^Lunge at ', 'Attack '),(r'^Gouge ', 'Slash '),(r'^Conjure ', 'Summon '),
  (r'\bdrawing strength from\b','using the power of'),
  (r'\bthe Abyss\b','the abyss'),(r'\bare Consumed by\b','are consumed by'),
  (r'\ba stack of\b','one stack of'),(r'\bstacking to\b','stacks up to'),
  (r'\bfoes?\b',lambda m:'enemies' if m[0].endswith('s') else 'enemy'),
  (r'\b(?:can’t|cannot|can not|can\'t) miss\b','always hits'),
  (r'\b(?:damage|Damage) over [Tt]ime\b','DoT'),
  (r'\b(?:heal|Heal) over [Tt]ime\b','HoT')]:
  s=re.sub(pattern,meaning,s)
 return s

def _restore_masked(source, names):
 # Translate entire sentences. Reject missing or duplicated names, durations and percentages.
 if not re.search('[a-zA-Z]',re.sub(r'X\d+X','',source)):return re.sub(r'X(\d+)X',lambda m:names[int(m[1])],source)
 def valid(value,token):
  def values(t):return sorted(re.findall(r'\d+(?:[.,]\d+)?%?',re.sub(token,'',t).replace(',','.')))
  return sorted(map(int,re.findall(token,value)))==list(range(len(names))) and values(value)==values(source)
 pat=r'X(\d+)X'
 if engine is None:predict([])
 for fmt,mark,beam in [('X%dX',r'[Xx]\s*(\d+)\s*[Xx]',3),('ZQ%dZ',r'ZQ\s*(\d+)\s*Z',3)]:
  src=re.sub(pat,lambda m:fmt%int(m[1]),source)
  result=engine.translate_batch([enc.encode(src,out_type=str)+['</s>']],beam_size=beam,max_decoding_length=420,repetition_penalty=1.04)
  out=re.sub(mark,r'X\1X',dec.decode(result[0].hypotheses[0])).strip()
  if out and valid(out,pat):
   return re.sub(pat,lambda m:names[int(m[1])],out)
 return None

def _class_body(skill,body,hostile):
 exact=_reviewed(body)
 if exact:return body.replace(body.strip(),exact)
 def sentence(s):
  ready=_mechanic(s)
  if ready:return ready
  names_to_keep={}
  def protect(m):
   tag='MuName'+chr(65+len(names_to_keep))
   names_to_keep[tag]=m[0]
   return tag
  protected=re.sub(r"\b(?:Consumed by the Abyss|[A-Z][\w'’-]+ (?:by the|of the|from the) [A-Z][\w'’-]+)(?= (?:is|will|increases|reduces|decreases|lasts|stacks|applies|deals|grants|on|for|to|and|has)\b|[.,:!?]|$)",protect,s)
  plain=_combat_source(protected,skill)
  masked,tokens=mask(explicit_scope(combat_language(plain),hostile))
  v=_restore_masked(masked,tokens)
  if not v:
   # Use literal names if both marker styles fail, never splice fragments of prose.
   literal=predict([plain])[0]
   if sorted(re.findall(r'\d+',literal))!=sorted(re.findall(r'\d+',plain)):return s
   if any(name in plain and name not in literal for name in tokens):return s
   v=literal
  v=finish_combat(v).replace('MuSkillName',skill)
  for tag,name in names_to_keep.items():v=v.replace(tag,name)
  v=re.sub(r'\b(?:o )?seu (?=velocidade|resistência|chance|esquiva|defesa|precisão|cura|força|destreza|sabedoria|inteligência)', 'sua ',v)
  v=re.sub(r'\b(?:a )?sua (?=dano|poder|custo)', 'seu ',v)
  for bad,good in [('o dano do alvo recebido','o dano que o alvo recebe'),('danos maciços','muito dano'),('dano maciço','muito dano'),('Ataque seu alvo com um ataque','Atinge o alvo com um ataque'),('Dá-lhe um','Concede a você um'),('Dá-lhe uma','Concede a você uma'),('a si mesmo','em você'),('todas as acúmulos','todos os acúmulos'),('danos de saída','dano causado'),('de saída de dano','de dano causado'),('aos seus inimigos','aos inimigos'),('o dano do alvo em','o dano causado pelo alvo em'),('todas as acúmulos','todos os acúmulos'),('uma pilha de','um acúmulo de'),('uma acumulação de','um acúmulo de'),('cada pilha de','cada acúmulo de'),('pilhas de','acúmulos de'),('uma pilha','um acúmulo'),('a tua ','a sua '),('o teu ','o seu '),('ataque automático','ataque básico'),('seu chance','sua chance'),('danos causados','dano causado'),('danos recebidos','dano recebido'),('Lash para fora','Ataca'),('Ligar seus oponentes','Imobiliza os inimigos')]:v=v.replace(bad,good)
  v=re.sub(r'^(Atacar|Aplicar|Aplique|Conceder|Causar|Infligir|Invocar|Libertar|Aumentar|Reduzir|Consumir|Golpear)\b',lambda m:{'Atacar':'Ataca','Aplicar':'Aplica','Aplique':'Aplica','Conceder':'Concede','Causar':'Causa','Infligir':'Inflige','Invocar':'Invoca','Libertar':'Libera','Aumentar':'Aumenta','Reduzir':'Reduz','Consumir':'Consome','Golpear':'Golpeia'}[m[0]],v)
  v=re.sub(r'\bo (?=velocidade|resistência|chance|esquiva|defesa|precisão|cura|força|destreza|sabedoria|inteligência)', 'a ',v)
  v=re.sub(r'\b(?:Em|Com|Aos) (\d+) pilhas\b',r'Com \1 acúmulos',v)
  v=re.sub(r'\b(\d+) pilhas\b',r'\1 acúmulos',v)
  v=v.replace('são Consumed by the Abyss','sofrem o efeito Consumed by the Abyss').replace('é Consumed by the Abyss','sofre o efeito Consumed by the Abyss')
  v=re.sub(r'\bpor (\d+(?:[.,]\d+)?%)',r'em \1',v)
  v=re.sub(r'\b(\d+%) (velocidade|dano|chance|resistência|esquiva)\b',r'\1 de \2',v)
  v=re.sub(r'\b(acumula|acumular|empilha) até (\d+)(?!\d| vezes)',r'acumula até \2 vezes',v,flags=re.I)
  return v
 def line(s):
  if not s.strip():return s
  direct=_reviewed(s)
  if direct:return s.replace(s.strip(),direct)
  if re.search(r'<[^>]+>',s):
   rich=sentence(s.strip())
   if re.findall(r'<[^>]+>',rich)!=re.findall(r'<[^>]+>',s):return None
   return s.replace(s.strip(),rich)
  return ''.join(sentence(t) if t.strip() else t for t in re.split(r'(?<=[.!?])(\s+)(?=[A-Z("\d])|(^\s+|\s+$)',s) if t)
 parts=re.split(r'(\n|<br\s*/?>)',body,flags=re.I)
 for i in range(0,len(parts),2):
  parts[i]=line(parts[i])
  if parts[i] is None:return None
 return area_and_targets(''.join(parts))


def translate(src):
 title,sep,text=src.partition('</b>')
 hi,sep2,body=text.replace('\r\n','\n').partition('\n\n')
 if re.match(r'^An? <font\b',body) and '\n\n' in body:
  block,sep2,body=body.partition('\n\n')
  hi+='\n\n'+block
 if not sep2 and 'Passive Ability' in hi:
  hi,_,body=hi.partition('Passive Ability</font>');hi+='Passive Ability</font>';sep2=''
 if not sep2 and not 'Passive Ability' in hi and '\n' in hi.strip():
  a=hi.split('\n')
  if len(a)>4:hi='\n'.join(a[:4]);body='\n'.join(a[4:]);sep2='\n'
 for verb,phrase in [('status skill that applies to','Habilidade de efeito de'),('attack that deals damage to','Ataque de'),('skill that heals','Habilidade de')]:
  if verb in hi:
   hi=re.sub(r'(?m)^An? (?=<font\b)',phrase+' ',hi).replace(verb,{'status skill that applies to':'que afeta','attack that deals damage to':'que causa dano a','skill that heals':'que cura'}[verb])
 for a,b in header:hi=hi.replace(a,b)
 hi=hi.replace('Habilidade de efeito de','Habilidade de').replace('que afeta você.', 'que afeta você.')
 if title not in ('<b>Consumable','<b>Potions') and body:
  pt=_class_body(title.removeprefix('<b>'),body,'hostile targets.' in text or "#AA3300'>1 target." in text)
  if pt is not None:return title+sep+hi+sep2+pt
 lines=re.split(r'(\n|<br\s*/?>)',body,flags=re.I)
 todo=[]
 for i in range(0,len(lines),2):
  ln=lines[i].strip()
  if not ln:continue
  ready=rule(ln)
  if ready:lines[i]=lines[i].replace(ln,ready);continue
  stat=re.fullmatch(r"(.+?:\s*)?([+-]\d+(?:\.\d+)?%)\s+([\w ]+?)\s+(?:to|on)\s+(self|yourself|(?:the )?(?:target|enemy|opponent))([.!]?)",ln,re.I)
  if stat:
   label=stats.get(stat[3].title())
   if label:
    who='em você' if stat[4].lower() in ('self','yourself') else 'no alvo'
    lines[i]=lines[i].replace(ln,(stat[1] or '')+stat[2]+' de '+label+' '+who+stat[5]);continue
  clean,tokens=mask(explicit_scope(combat_language(ln),'hostile targets.' in text or "#AA3300'>1 target." in text))
  if not re.search('[a-zA-Z]',re.sub(r'X\d+X','',clean)):lines[i]=re.sub(r'X(\d+)X',lambda m:tokens[int(m[1])],clean)
  else:todo.append((i,ln,clean,tokens))
 if todo:
  for (i,ln,clean,tokens),v in zip(todo,predict([t[2] for t in todo])):
   v=re.sub(r'[Xx]\s*(\d+)\s*[Xx]',r'X\1X',v)
   if sorted(re.findall(r'\d+',re.sub(r'X\d+X','',clean)))!=sorted(re.findall(r'\d+',re.sub(r'X\d+X','',v))) or sorted(int(n) for n in re.findall(r'X(\d+)X',v))!=list(range(len(tokens))):
    pieces=re.split(r'(X\d+X)',clean)
    ids=[j for j in range(0,len(pieces),2) if re.search('[a-zA-Z]',pieces[j])]
    if ids:
     for j,tx in zip(ids,predict([pieces[j].strip() for j in ids])):pieces[j]=pieces[j].replace(pieces[j].strip(),tx)
    v=''.join(pieces)
   v=re.sub(r'X(\d+)X',lambda m:tokens[int(m[1])],v)
   v=re.sub(r'\bpor (\d+(?:[.,]\d+)?%)',r'em \1',v)
   v=v.replace('danos recebidos','dano recebido').replace('danos causados','dano causado').replace('dano de saída','dano causado').replace('ataque automático','ataque básico').replace('a tua ','a sua ').replace('o teu ','o seu ')
   for a,b in [('Empilha','Acumula'),('empilha','acumula'),('pilhas','acúmulos'),('uma pilha','um acúmulo'),('Aplica-se a DoT','Aplica um DoT'),('Aplica-se um','Aplica um'),('em si mesmo','em você'),('a si mesmo','a você'),('Causar dano','Causa dano'),(' e aplicar ',' e aplica '),('o dano que recebem','o dano recebido'),('aumentando seu dano causado','aumentando o dano que você causa'),('segundos, acumula','segundos. Acumula')]:v=v.replace(a,b)
   v=re.sub(r'\bo seu (?=chance|esquiva|resistência|velocidade|aceleração|defesa|vida|força|destreza|cura|sabedoria|precisão)', 'a sua ',v)
   v=re.sub(r'\bseu (?=chance|esquiva|resistência|velocidade|aceleração|defesa|vida|força|destreza|cura|sabedoria|precisão)', 'sua ',v)
   v=re.sub(r'\bo (velocidade|aceleração|esquiva|chance de crítico|chance de acerto|defesa|resistência|vida|cura)\b',r'a \1',v)
   v=re.sub(r'\b(da|do) seu máximo de HP\b','do seu HP máximo',v)
   v=re.sub(r'\b(este|Este) aura',lambda m:'Esta aura' if m[1]=='Este' else 'esta aura',v)
   v=re.sub(r'\b(os|a|as) dano\b','o dano',v)
   v=re.sub(r'\b(\d+%)(?: de)? dano (físico|mágico|híbrido|verdadeiro)',r'\1 de dano \2',v)
   v=re.sub(r'\b(\d+) mana\b',r'\1 de mana',v)
   if ln.startswith(('Deals ','Deal ')) and re.match(r'^\d+% de dano',v):v='Causa '+v
   if ln.startswith(('Applies ','Apply ')):v=re.sub(r'^(Aplicável|Aplicar|Aplica-se|Aplicando|Aplique) ', 'Aplica ',v)
   if ln.startswith(('Grants you ','Gives you ')):v=re.sub(r'^(Dá-lhe|Concede-lhe|Dá a você) ','Concede a você ',v)
   if ln.startswith('Heals you '):v=v.replace('Cura-o em ','Recupera ').replace('Cura-te em ','Recupera ')
   v=v.replace('seu chance','sua chance').replace('Aplicar um','Aplica um').replace('Aplica-se um','Aplica um')
   if re.search(r'\byour (?:outgoing )?damage\b',ln,re.I):
    v=re.sub(r'\b(?:o seu|o|seu) dano (?!do |dos |da |das |recebido|causado|que |de |em área)(?=em |por )','o dano que você causa ',v)
   if re.search(r"\b(?:their|(?:target|opponent|enemy)'s) (?:outgoing )?damage\b",ln,re.I):
    v=v.replace('o dano do alvo','o dano que o alvo causa').replace('o dano dos inimigos','o dano que os inimigos causam')
   lines[i]=lines[i].replace(ln,finish_combat(v))
 return title+sep+hi+sep2+area_and_targets(''.join(lines))
def consumable(data):
 import re
 s=data[len('<b>MuConsumable1</b>'):]
 key="<font size='10' color='#FFFFFF'>"
 before,sep,after=s.partition(key)
 desc,end,rest=after.rpartition('<br></font>')
 if not sep or not end:return s
 stats_pt={'strength':'força','dexterity':'destreza','wisdom':'sabedoria','endurance':'resistência (END)','luck':'sorte','intellect':'inteligência','haste':'velocidade (Haste)','critical strike chance':'chance de crítico','critical hit chance':'chance de crítico','spell power':'poder mágico','attack power':'poder de ataque','damage dealt':'dano causado','all damage':'dano total','damage resistance':'resistência a dano','critical strike damage':'dano crítico','crit damage':'dano crítico','mana costs':'custo de mana','healing':'cura','healing power':'poder de cura','dodge':'esquiva','hit chance':'chance de acerto','accuracy':'precisão','evasion':'esquiva','damage':'dano','physical damage':'dano físico','magical damage':'dano mágico','magic damage':'dano mágico','outgoing damage':'dano causado','defense':'defesa','health':'vida','mana':'mana','maximum health':'vida máxima','max health':'vida máxima','maximum mana':'mana máxima','all stats':'todos os atributos','all resistances':'todas as resistências'}
 stats_pt.update({'str':'força (STR)','dex':'destreza (DEX)','end':'resistência (END)','int':'inteligência (INT)','wis':'sabedoria (WIS)','luk':'sorte (LUK)','critical damage':'dano crítico','crit chance':'chance de crítico','crit rate':'chance de crítico','outgoing damage':'dano causado','damage output':'dano causado','incoming damage':'dano recebido','healing received':'cura recebida','mana cost':'custo de mana','spell damage':'dano mágico'})
 duration={'sec':'segundo','second':'segundo','min':'minuto','minute':'minuto','hour':'hora','hr':'hora'}
 def bonus(sentence):
  text=sentence.strip()
  limit=re.fullmatch(r'(?:Does not|Cannot|Can not|Doesn.t) stack with other (tonics?|elixirs?|potions?|consumables?)[.!]?',text,re.I)
  if limit:
   noun={'tonic':'tônicos','potion':'poções','elixir':'elixires','consumable':'consumíveis'}[limit[1].lower().rstrip('s')]
   return sentence.replace(text,'Não se acumula com '+('outras ' if noun=='poções' else 'outros ')+noun+'.')
  if not text or not re.search('[A-Za-z]',text) or re.match(r'^(?:item id:|https?://)',text,re.I):return sentence
  key=' '.join(text.replace('’',"'").lower().split())
  parenthetical=key.startswith('(') and key.endswith(')')
  base=key.strip('() .!')
  fixed={
   'greatly heightens combat ability, but damages you over time when consumed':'Aumenta muito seu poder de combate, mas faz você sofrer dano ao longo do tempo.',
   "drains some of the target's hp and gives it to you":'Drena parte da vida do alvo e a transfere para você.',
   'this spell forces your target to focus their attacks on you and causes them to attack recklessly lowering their damage for 10 seconds':'Obriga o alvo a atacar você de forma imprudente, reduzindo o dano que ele causa por 10 segundos.',
   'taunt effects do not work on players':'Efeitos de Taunt não funcionam contra jogadores.',
   'this potion grants 50% evasion, 20% haste, and a heal-over-time effect when consumed':'Concede 50% de esquiva, 20% de velocidade (Haste) e um HoT (Cura).',
  }
  tip=fixed.get(base)
  if re.fullmatch(r'(?:these |the )?scrolls? must be equipped (?:in order )?to be used (?:from|on|in) (?:your |the )?action ?bar',base):
   tip='Equipe o pergaminho para usá-lo na barra de habilidades.'
  if tip:
   return sentence.replace(text,'('+tip+')' if parenthetical else tip)
  text0=text
  text=re.sub(r'^Use (?:this (?:elixir|tonic|potion) )?to (?=increase |boost |raise |reduce |restore |recover )','',text,flags=re.I)
  m=re.fullmatch(r'(Increases?|Raises?|Boosts?|Reduces?|Decreases?|Restores?|Recovers?) (?:your )?([a-z ]+?)(?: by)? ([\d.,]+%?)(?: for (\d+) (sec|second|min|minute|hour|hr)s?)?([.!]?)',text,re.I)
  if m and m[2].lower() in stats_pt:
   verb='Reduz' if m[1].lower().startswith(('red','dec')) else 'Recupera' if m[1].lower().startswith(('rest','rec')) else 'Aumenta'
   stat=stats_pt[m[2].lower()]
   article='sua' if stat.split()[0] in ('força','destreza','sabedoria','resistência','sorte','inteligência','velocidade','chance','cura','esquiva','precisão','evasão','defesa','vida','mana') else 'seu'
   if stat.startswith(('todos','todas')):article=''
   value=f'{verb} em {m[3]} {article} {stat}'.replace('  ',' ')
   if m[4]:value+=f' por {m[4]} '+duration[m[5].lower()]+('s' if m[4]!='1' else '')
   value+=m[6]
  else:
   value=translate('<b>Consumable</b>\nPhysical\n\n'+text).split('\n\n',1)[-1]
   if sorted(re.findall(r'[+-]?\d+(?:[.,]\d+)?%?',text))!=sorted(re.findall(r'[+-]?\d+(?:[.,]\d+)?%?',value)) or '<' in value or '>' in value:
    # Keep exact amounts if the model changed or omitted a number.
    parts2=re.split(r'([+-]?\d+(?:[.,]\d+)?%?)',text)
    ids=[j for j in range(0,len(parts2),2) if re.search('[A-Za-z]',parts2[j])]
    if not ids:return sentence
    for j,pt in zip(ids,predict([parts2[j].strip() for j in ids])):
     if re.search(r'[<>\d]',pt):return sentence
     parts2[j]=parts2[j].replace(parts2[j].strip(),pt)
    value=''.join(parts2)
  value=value.replace('de saúde','de vida').replace('sua produção de dano','o dano que você causa').replace('sua saída de dano','o dano que você causa')
  return sentence.replace(text0,value)
 parts=re.split(r'(<[^>]+>|\r?\n|(?<=[.!?])\s+)',desc)
 for i in range(0,len(parts),2):parts[i]=bonus(parts[i])
 return before+sep+''.join(parts)+end+rest



# Quest description only. Names and commands are opaque to the language model.
_quest_review={"Hiyas hero! You are just in time. Twilly has heard that Kuro, the river monster, is causing trouble for the fishermen who supply all of Greenguard Forest with fresh fish! I'll make you a deal... If you deal with Kuro and bring Twilly the Muck Covered Chest that he carries, then Twilly will open it for you. You may find one or more of the items below and you can keep whatever you find! You will find Kuro on the shore of the River in southern Greenguard.": 'Oiê, herói! Você chegou bem na hora. Twilly soube que Kuro, o monstro do rio, está dando trabalho aos pescadores que abastecem toda a Greenguard Forest com peixe fresco! Vamos fazer um acordo? Se você enfrentar Kuro e trouxer para Twilly o Muck Covered Chest que ele carrega, Twilly vai abri-lo para você. Lá dentro pode haver um ou mais dos itens abaixo. Tudo o que encontrar é seu! Você encontrará Kuro na margem do rio, no sul de Greenguard.', 'Do you have a membership to AQWorlds? If so then you get TWO FREE bonus Magic Treasure Chest Keys per month! You can get two more on the 1st of each new month anytime during the month. Just Accept and Complete this quest!': 'Você tem uma assinatura do AQWorlds? Então tem direito a duas chaves mágicas grátis de Treasure Chest por mês! A partir do primeiro dia de cada mês, você pode resgatar mais duas a qualquer momento até o fim do mês. É só aceitar e concluir esta missão!', "Hiyas! Twilly need a little more help! The nights here in Battleon are cold, mostly because Twilly stands out here on this stump all night. Twilly has a magic log and It will keep Cleric Joy and me warm all night long but I need some MAGIC HAY to start a fire with. The scarecrows at the Farms are full of the stuff! Head east through Greenguard to the farms and bring Twilly a handful of MAGIC HAY! I'll reward you with a nice new hat!": 'Oiê! Twilly precisa de mais uma ajudinha! As noites em Battleon são frias, ainda mais para Twilly, que passa a noite toda aqui em cima deste toco. Tenho uma tora mágica para que Cleric Joy e eu fiquemos aquecidos a noite toda, mas preciso de um pouco de MAGIC HAY para acender a fogueira. Os espantalhos de Farms estão cheios disso! Siga para o leste, atravesse Greenguard até as fazendas e traga um punhado de MAGIC HAY para Twilly! Vou te dar um belo chapéu novo como recompensa!', 'I heard that Twilly got a message today about dark and shiny things being found inside the Treasure Chests dropping from monsters around Lore. I do not know where you can find a Dark Gem. O_O If you find things like this, I will help you open it... If you are sure?': 'Ouvi dizer que Twilly recebeu uma mensagem hoje. Estão encontrando coisas escuras e brilhantes nos Treasure Chests que os monstros deixam pelo mundo de Lore. Não sei onde você pode encontrar uma Dark Gem. O_O Se encontrar algo assim, posso ajudar você a abrir o baú... Tem certeza de que quer fazer isso?'}

_quest_review.update({"Lady Celestia asked me to go back to where you last saw Auriga, and look for anything he may have left behind. She didn't want to bother you because the place is still drenched in Dragonsbane… but I figured you'd want to learn more, too.": 'Lady Celestia me pediu para voltar ao lugar onde você viu Auriga pela última vez e procurar qualquer coisa que ele possa ter deixado para trás. Ela não queria incomodar você porque o lugar ainda está encharcado de Dragonsbane… mas achei que você também ia querer saber mais.', "Legendary Heroes are some of Lore's most skilled and valued heroes. As our way of showing appreciation for your dedication, choose a free 1 hour boost every day you return to battle!": 'Os Legendary Heroes estão entre os heróis mais habilidosos e respeitados de Lore. Como agradecimento pela sua dedicação, oferecemos um bônus grátis de 1 hora à sua escolha a cada dia que você voltar à batalha!', "That invasion you came to warn us about? It's already started. Grab your weapon and help me fend them off!": 'Sabe aquela invasão sobre a qual você veio nos avisar? Já começou! Pegue sua arma e me ajude a repelir os invasores!'})

_quest_review.update({'Time to put on your tooth fairy costume and go get me some teeth, Hero! Just beat them out of any monsters you run into. No time for questions, go GO!': 'É hora de vestir sua fantasia de fada do dente e trazer alguns dentes para mim, herói! Pode ser de qualquer monstro que encontrar pelo caminho. É só dar uns bons golpes para os dentes voarem! Não há tempo para perguntas. Vá, depressa!', "A manifestation of the new God of the Depths has appeared on sacred ground. This is where Kathool was reborn, and it is where your will to survive will be tested. Dive into the coldest and darkest corner of the sea floor, and ready your hands and teeth. Triumph over Kathool's challenge and enjoy the feast. If you bring back a morsel, I would be willing to share Adeptus relics of great interest.": 'Uma manifestação do novo Deus das Profundezas surgiu em solo sagrado. Foi ali que Kathool renasceu, e é ali que sua vontade de sobreviver será posta à prova. Mergulhe no recanto mais frio e sombrio do fundo do mar e prepare as mãos e os dentes. Supere o desafio de Kathool e aproveite o banquete. Se trouxer uma porção do banquete para mim, posso lhe dar algumas relíquias Adeptus que vão despertar seu interesse.'})

# In quest instructions, the opening capital often marks an imperative.
_quest_actions=set("""Dive Triumph Sneak Plunge Vanquish Unleash Slaughter Escort Swim Sail Hunt Conquer Overcome Challenge Venture Descend Ascend Enter Infiltrate Chase Track Investigate Scour Search Journey Cross Head Defeat Return Obtain Loot Gather Help Speak Report Bring Take Find Protect Fight Save Free Rescue Reach Ride Lead Escape Steal Assist Slay Kill Attack Repel Defend Collect Grab Travel Go Retrieve Walk Climb Run Survive Destroy Clear Deliver Meet Visit Break Pick Drive Use Forge Recover Rally Prove Eliminate Learn Summon Approach Get Cleanse Purify Dispel Restore Uncover Unlock Open Explore Make Follow Beat Seal Ready Equip Guard Liberate Burn Crush Face Stop Battle Prepare Send Show Give Plant Secure Locate Put Acquire Craft Strike Join""".split())
_quest_forms=dict(pair.split('/') for pair in """
pegar/pegue ajudar/ajude procurar/procure levar/leve entregar/entregue usar/use proteger/proteja seguir/siga salvar/salve atacar/ataque explorar/explore viajar/viaje ir/vá reunir/reúna recuperar/recupere eliminar/elimine resgatar/resgate derrotar/derrote encontrar/encontre coletar/colete recolher/recolha voltar/volte falar/fale trazer/traga matar/mate destruir/destrua mergulhar/mergulhe triunfar/triunfe superar/supere desfrutar/desfrute aproveitar/aproveite preparar/prepare entrar/entre roubar/roube escapar/escape enfrentar/enfrente libertar/liberte defender/defenda lutar/lute vencer/vença conduzir/conduza escoltar/escolte nadar/nade chegar/chegue abrir/abra fechar/feche descer/desça subir/suba descobrir/descubra investigar/investigue obter/obtenha conseguir/consiga correr/corra apanhar/pegue dar/dê dizer/diga contar/conte expulsar/expulse retornar/retorne impedir/impeça caçar/cace rastrear/rastreie atravessar/atravesse liberar/libere invocar/invoque andar/ande mostrar/mostre provar/prove visitar/visite afastar/afaste deixar/deixe limpar/limpe capturar/capture
""".split())
def _quest_grammar(src,text):
 text=re.sub(r'\b([Ss]e|[Qq]uando) (você )?(trazer|fazer|dizer|ver|vir|ter|poder|saber|conseguir)\b',
  lambda m:m[1]+' '+(m[2] or '')+dict(trazer='trouxer',fazer='fizer',dizer='disser',ver='vir',vir='vier',ter='tiver',poder='puder',saber='souber',conseguir='conseguir')[m[3]],text) if re.match(r'^(?:If|When) you (?:bring|do|make|say|see|come|have|can|know)\b',src,re.I) else text
 if re.match(r'^(?:If|When) you\b',src,re.I):
  text=re.sub(r'^([Ss]e|[Qq]uando) (?:tu )?((?:me |nos |lhe )?)(\w+(?:ar|er|ir))es\b',r'\1 você \2\3',text)
 first=src.split()[0].capitalize()
 if first not in _quest_actions:return text
 text=re.sub(r'^Mata\b','Mate',text)
 text=re.sub(r'\be traz-me\b','e me traga',text)
 text=re.sub(r'^Esgueirar-se\b','Esgueire-se',text)
 text=re.sub(r'^(\w+)(-me)?\b',lambda m:(_quest_forms[m[1].lower()].capitalize()+('-me' if m[2] else '')) if m[1].lower() in _quest_forms else m[0],text)
 # Only coordinate commands, not infinitives after "para", "precisa" etc.
 if text.split()[0].lower().split('-')[0] in _quest_forms.values() or text.startswith('Esgueire-se'):
  text=re.sub(r'^([^,;.!?]+?) e (me )?(\w+)(-me)?\b',lambda m:m[0] if m[3] not in _quest_forms or re.search(r'\b(?:para|precisa|pode|deve|quer|ajude a|comece a|tente)\b',m[1],re.I) else m[1]+' e '+('me ' if m[2] or m[4] else '')+_quest_forms[m[3]],text)
 return text
def _quest_predict(query,pat,count):
 # Select a fluent alternative only if it preserves each protected token.
 if engine is None: predict([])  # Load the shared translator on demand.
 ids=enc.encode(query,out_type=str)+['</s>']
 candidates=engine.translate_batch([ids],beam_size=3,num_hypotheses=3,max_decoding_length=420,repetition_penalty=1.04)[0]
 options=[]
 for tokens in candidates.hypotheses:
  text=dec.decode(tokens).strip()
  if not text or sorted(map(int,re.findall(pat,text)))!=list(range(count)): continue
  residue=re.sub(pat,'',text)
  if re.search(r'ZQ|Q\d+Z',residue):continue
  penalty=len(re.findall(r"\b(?:the|your|their|them|and|from|about|help|grab|bring|kill|find|defeat|collect|please|must|need|our|this|those|there)\b|'s\b",residue,re.I))
  if text==query:penalty+=2
  if re.search(r"\b(?:vossa|vosso|vós|tu|teu|tua|tuas|teus|convosco|consigo)\b|(?:ar|er|ir)-te\b|(?:ares|eres|ires) o\b",residue,re.I):penalty+=1
  if query.split()[0] in _quest_actions and text.split()[0]==query.split()[0]:penalty+=2
  options.append((penalty,text))
  if not penalty:break
 return min(options,key=lambda pair:pair[0])[1] if options else ''

def quest_description(source):
 key=" ".join(source.split())
 checked=_quest_review.get(key) or _quest_review.get(key.replace("’","'"))
 if checked:return checked
 if not source.strip(): return source
 if ' '.join(source.replace('’',"'").split()) == "Hiyas! Twilly is happy to see a brave adventurer like you in town, because I need some help! That nasty Zorbak stole my special Staff, and I can't heal anyone without it! I can make a new one, but I need a branch from the magic Treant on the Farm first! Can you help Twilly out? (Return to Twilly in front of Battleon once you have found a Treant branch.)":
  return "Oiê! Twilly está feliz de ver alguém tão valente como você na cidade, porque preciso de ajuda! Aquele malvado do Zorbak roubou meu cajado especial e, sem ele, não consigo curar ninguém! Posso fazer outro, mas primeiro preciso de um galho do Treant mágico da Farm. Pode ajudar o Twilly? (Volte até Twilly na entrada de Battleon quando encontrar um galho de Treant.)"
 ordinary=set('''A Abandon Accompany Acquire Activate Advance Aid Aim Allow Ambush Approach Arm Assemble Attack Avoid Awaken Banish Bash Begin Believe Better Beware Block Break Burn Bust Call Carry Cast Chase Climb Close Combine Confront Consider Continue Convince Cross Crush Curse Cut Dare Decide Deep Deliver Dig Discover Disrupt Drag Drink Drop Eliminate End Enjoy Enough Escape Escort Ever Examine Expect Face Fear Fetch Fill Fix Fly Focus Force Forget Forgive Form Free Gain Grab Great Guard Guide Hang Heal Hear Hide Hit Hope Imagine Indeed Infiltrate Interrupt Into Knock Last Lead Light Listen Loot Lost Manage Meet Miss Most Never Nice Offer Pass Place Plant Play Pray Promise Pull Push Quickly Raise Ready Reclaim Recover Restore Rid Ride Rush Seal Set Share Shoot Smash Sneak Somehow Soon Sounds Spend Stand Stay Steal Strike Study Surprised Survive Throw Together Touch Train Trust Uncover Unlock Watch Whatever Whenever Whether Wipe Wish Wonder Work Worry Wouldn't Yesterday Yet Above Accept Adventurer After Again Ah All Alright Also Although Amazing An And Another Anyone Are Aren't Around As Ask At Back Battle Be Beat Because Before Behind Behold Beware Bonus Brave Break Bring Build But Buy By Can Can't Capture Catch Challenge Check Choose Clear Click Collect Come Complete Congratulations Could Couldn't Craft Cut Deal Defeat Defend Deliver Despite Destroy Did Didn't Do Does Doesn't Don't Drive Each Earn Enter Equip Even Every Everyone Everything Excellent Explore Fight Finally Find Finish First Follow For Fortunately Free From Gather Get Give Go Good Great Greetings Had Hail Happy Has Have Haven't He He'll He's Head Hello Help Her Here Here's Hero Heroes Hey Hi Hint His Hiyas Hmm Hmmmmm Hold How How's Hunt Hurry I I'd I'll I'm I've If In Inside Investigate Is Isn't It It's Its Join Just Keep Kill Know Lead Learn Leave Let Let's Like Listen Locate Look Make Many May Maybe Me Meet Might More Move Must My Need Next No Nobody Not Note Nothing Now Obtain Of Oh Okay On Once One Only Open Or Ouch Our Outside Pay Perhaps Pick Please Prepare Protect Prove Put Quest Race Reach Read Really Recover Recruit Remember Remove Report Rescue Retrieve Return Reward Run Save Search See Seek Send Shall She She'll She's Should Show Since Slay Smell So Some Someone Something Speak Start Steal Still Stop Summon Survive Take Talk Tell Test Thank Thanks That That's The Their Then There There's These They They'll They're Think This Those Three Through Time Tip To Track Travel Try Turn Two Under Unfortunately Unless Until Use Visit Wait Walk Want Was Way We We'd We'll We're We've Welcome Well Were What What's When Where Where's Which While Who Who's Whoa Why Will Win With Without Won't Would Wouldn't Wow Yes Yikes You You'll You're You've Your Yours'''.split())
 word=r"[A-Z][\w]*(?:[-'’][A-Za-z0-9]+)*"
 tokens=re.compile(r"https?://[^\s]+|/(?:join\s+)?[\w-]+|<[^>\n]+>|\[[^\]\n]+\]|\b"+word+r"|\d+(?:[.,]\d+)*[%º]?")
 def mask(line):
  line=re.sub(r'\b(?:GO|HURRY|NOW|RUN|QUICKLY|HERO|HELP|STOP|FIGHT|SAVE|DESTROY)\b',lambda m:m[0].lower(),line)
  line=re.sub(r'[,!] Hero(?=[,!.?]|$)',lambda m:m[0].lower(),line)
  # Formatting and button captions in prose are not named entities.
  line=re.sub(r'\b(\d+)(?:st|nd|rd|th)\b',lambda m:m[1]+'º',line)
  line=re.sub(r'\b(?:ACCEPT|COMPLETE|QUESTS?|FREE|BONUS|ONE|TWO|THREE|FOUR|FIVE|SIX|SEVEN|EIGHT|NINE|TEN|FIRST|EACH|MONTH|EVERY|DAILY|WEEKLY|ONLY|JUST|MORE|NOT|MUST|ALL|AND|OR|YOU|CAN|GET|REWARD|REWARDS|RETURN|KILL|DEFEAT|BRING|COLLECT|IF|THEN|PLEASE)\b',lambda m:m[0].lower(),line)
  line=re.sub(r'\b(Accept|Complete|Turn In|Collect|Defeat|Return|Bring|If|Then|Please|Just|Quest|Quests)\b(?!\s+(?:of|[A-Z][a-z]+\s+of)\b)',lambda m:m[0].lower() if m.start() else m[0],line)
  spans=[]
  for match in tokens.finditer(line):
   a,b=match.span()
   token=match.group()
   if token.endswith(("'s","’s")) and token not in ordinary and not re.match(r'\s+[A-Z]',line[b:]):
    b-=2;token=token[:-2]
   if token in ("I'm","I've","I'll","I'd","I","You","We're","We'll","You're","It's","The","A","An","And","Or","It","My","We","They","He","She"):continue
   # Determine grammatical position before hiding potential names.
   lead=re.sub(r'^(?:<[^>]+>|[\s\-•*(“"])+','',line[:a])
   tail=line[b:]
   if not lead and re.fullmatch('[A-Z][a-z]+',token):
    if re.match(r"\s+(?:the|your|our|their|my|these|those|them|me|us|a|an|into|through|across|against|towards?|down|up|out|back|away|over|under|from)\b",tail) and not re.match(r' the [A-Z]',tail):continue
    if token in _quest_actions and not re.match(r"['’]s\b|\s+(?:was|is|has|had|will|can|wants|needs|said|told|of)\b",tail):continue
   if token.replace('’',"'") in ordinary and (not re.sub(r'^(?:<[^>]+>|[\s\-•*])+','',line[:a]).strip(' (\"“‘') or line[:a].rstrip().endswith(('.', '!', '?', ':', '('))):continue
   if token in ordinary and re.search(r'\b(?:and|then|or|please|to|must|can|should|will|need to|you)\s+$',line[:a],re.I) and not re.match(r'\s+(?:of |[A-Z])',line[b:]):continue
   if spans and line[spans[-1][1]:a] in (' ',' of ',' of the ',' the ',' and the ',' in the ',' de ') and line[spans[-1][0]].isupper() and token[0].isupper():
    spans[-1]=(spans[-1][0],b)
   else: spans.append((a,b))
  parts=[];names=[];last=0
  for a,b in spans:
   parts.extend((line[last:a],'ZQ%dZ'%len(names)))
   names.append(line[a:b]);last=b
  parts.append(line[last:])
  return re.sub(r"(ZQ\d+Z)’s\b",r"\1's",''.join(parts)),names
 def sentence(s):
  if not re.search('[a-zA-Z]',s):return s
  if re.fullmatch(r'(?:just |simply )?accept (?:and|&) complete (?:this|the) quest[.!]?',s,re.I):return 'É só aceitar e concluir esta missão'+(s[-1] if s[-1] in '.!' else '.')
  if re.fullmatch(r'hi+y+a+s*[!.]?',s,re.I):return 'Oiê!'
  s=re.sub(r"\b(It|He|She|Here|There|That|What|Who|Where|How|Let|When|Why|You|I|We|They)’",r"\1'",s)
  if re.fullmatch(r"(?i)just beat them out of any monsters you run into[.!]?",s):
   return "Pode ser de qualquer monstro que encontrar pelo caminho. É só dar uns bons golpes para os dentes voarem!" if 'tooth fairy' in source.lower() else "É só bater nos monstros que encontrar pelo caminho até conseguir o que precisa!"
  if re.fullmatch(r"(?i)(?:no time for questions, )?go go[.!]*",s):return ("Não há tempo para perguntas. " if ',' in s else "")+"Vá, depressa!"
  masked,names=mask(s)
  for en,plain in [
   (r'swoop down','dive down'),(r'slaughter the beasts','defeat the beasts'),
   (r'escort the villagers to safety','lead the villagers to a safe place'),
   (r'triumph over','overcome'),(r'enjoy the feast','enjoy the banquet'),
   (r'bring back a morsel','bring me a small piece of food'),
   (r'sneak into','enter quietly into'),
   (r'help me fend them off','help me repel the attackers'),
   (r'fend off','repel'),(r'get rid of','eliminate'),(r'head back to','return to'),
   (r'keep an eye out for','look for'),
   (r'take down (?=ZQ|the (?:enemies|monsters|invaders))','defeat'),
   (r'(ZQ\d+Z) hour boost',r'boost lasting \1 hours')]:
   masked=re.sub(r'\b'+en+r'\b',lambda m:(m.expand(plain).capitalize() if m.start()==0 and not m[0].startswith('ZQ') else m.expand(plain)),masked,flags=re.I)

  if not re.search('[a-zA-Z]',re.sub(r'ZQ\d+Z','',masked)):return s
  gear=re.fullmatch(r'(?:Grab|Take|Pick up) your (weapon|weapons|sword|shield|gear|armor|bow|staff)(?: and (.+?))?([.!?]*)',masked,re.I)
  if gear and not names:
   item=dict(weapon='sua arma',weapons='suas armas',sword='sua espada',shield='seu escudo',gear='seu equipamento',armor='sua armadura',bow='seu arco',staff='seu cajado')[gear[1].lower()]
   if not gear[2]:return 'Pegue '+item+gear[3]
   goal=re.fullmatch(r'help me (protect|save|defend|repel|stop|fight|defeat) (the village|the town|the city|the attackers|the invaders|the monsters|them)',gear[2],re.I)
   if goal:
    verb=dict(protect='proteger',save='salvar',defend='defender',repel='repelir',stop='deter',fight='combater',defeat='derrotar')[goal[1].lower()]
    obj={'the village':'a vila','the town':'a cidade','the city':'a cidade','the attackers':'os invasores','the invaders':'os invasores','the monsters':'os monstros','them':'os inimigos'}[goal[2].lower()]
    return 'Pegue '+item+' e me ajude a '+verb+' '+obj+gear[3]
  atom=r'ZQ\d+Z'
  target=rf'(?:{atom} )?{atom}'
  commands=[

   (rf'(?:Go|Travel|Head) to (?:the )?({atom}) and (?:defeat|kill|slay|eliminate) (?:the )?({target})',r'Vá até \1 e derrote \2'),
   (rf'(?:Find|Locate|Seek) (?:the )?({target})(?: in| at) (?:the )?({atom})',r'Encontre \1 em \2'),
   (rf'(?:Collect|Gather|Retrieve|Fetch|Get|Grab) (?:the )?({target}) (?:from|in|at) (?:the )?({atom})',r'Obtenha \1 de \2' if ' from ' in masked else r'Colete \1 em \2'),
   (rf'(?:Bring|Deliver|Take|Return) (?:the )?({target}) to ({atom})',r'Leve \1 até \2'),
   (rf'(?:Find|Locate|Seek) (?:the )?({target})',r'Encontre \1'),
   (rf'(?:Grab|Pick up|Get|Retrieve|Fetch) (?:the )?({target})',r'Pegue \1'),
   (rf'(?:Go|Travel|Head) to (?:the )?({atom}) and (?:talk|speak) to ({atom})',r'Vá até \1 e fale com \2'),
   (rf'(?:Defeat|Slay|Kill) (?:the )?({target}) (?:in|at) (?:the )?({atom})(?: and return to ({atom}))?',r'Derrote \1 em \2'),
   (rf'Bring me (?:the )?({target}) from (?:the )?({atom})',r'Traga \1 de \2 para mim'),
   (rf'(?:Return|Go back) to ({atom})',r'Volte até \1'),
   (rf'(?:Speak|Talk) to ({atom})',r'Fale com \1'),
   (rf'(?:Defeat|Slay|Kill) (?:the )?({target})',r'Derrote \1'),
   (rf'(?:Gather|Collect) (?:the )?({target})',r'Colete \1'),
   (rf'Bring me (?:the )?({target})',r'Traga \1 para mim'),
  ]
  for expr,pt in commands:
   m=re.fullmatch(expr+r'([.!?]*)',masked)
   if m:
    phrase=m.expand(pt)+(' e volte até '+m[3] if len(m.groups())==4 and m[3] else '')+m.groups()[-1]
    return re.sub(atom,lambda t:names[int(t[0][2:-1])],phrase)
  if masked=='Get it back for me!':return 'Recupere isso para mim!'
  for form,pat in [('ZQ%dZ',r'ZQ\s*(\d+)\s*Z'),('[%d]',r'\[\s*(\d+)\s*\]')]:
   query=re.sub(r'ZQ(\d+)Z',lambda m:form%int(m[1]),masked)
   result=_quest_predict(query,pat,len(names))
   if result and sorted(map(int,re.findall(pat,result)))==list(range(len(names))) and not re.search(r'ZQ|Q\d+Z',re.sub(pat,'',result)):
    result=_quest_grammar(s,result)
    for en,br in [('vossa','sua'),('vosso','seu'),('vossos','seus'),('vossas','suas'),('ajuda-me','me ajude'),('siga-me','me siga'),('ajudar-me','me ajudar'),('dar-me','me dar'),('trazer-me','me trazer'),('dizer-me','me dizer'),('tua','sua'),('tuas','suas'),('teu','seu'),('teus','seus'),('equipa','equipe'),('objectivo','objetivo'),('Traz-me','Traga para mim'),('Dá-me','Dê para mim'),('Diz-me','Diga para mim'),('Ajuda-me','Me ajude'),('Preciso de sua ajuda','Preciso da sua ajuda')]:
     result=re.sub(r'\b'+en+r'\b',br,result)
    if re.search(r'\bquests?\b',s,re.I):
     for old,new in [('busca','missão'),('buscas','missões'),('quest','missão'),('quests','missões')]:
      result=re.sub(r'\b'+old+r'\b',new,result)
    return re.sub(pat,lambda m:names[int(m[1])],result)
  # If both token formats fail validation, retry with literal names.
  literal=_quest_predict(s,r'(?!)',0)
  if literal and all(x in literal for x in names):return _quest_grammar(s,literal)
  return s
 def line(s):
  if not s.strip():return s
  # Bound the encoder input even for long story paragraphs.
  if len(s)>480:
   cut=max(s.rfind(x,0,470) for x in ('. ','! ','? ','; '))
   if cut<80:cut=s.rfind(' ',0,470)-1
   if cut>0:return line(s[:cut+1])+line(s[cut+1:])
  return ''.join(sentence(t) if t.strip() else t for t in re.split(r'(?<=[.!?])(\s+)(?=[A-Z("\[])|(^\s+|\s+$)',s) if t)
 return ''.join(line(s) for s in re.split(r'(\r\n|\r|\n)',source))

if __name__=='__main__':
 for line in sys.stdin:
  try:
   src=json.loads(line)
   if src.startswith('<b>MuChat1</b>'):
    from chat_local import chat_translate
    print(json.dumps(chat_translate(src[len('<b>MuChat1</b>'):])),flush=True)
    continue
   print(json.dumps(quest_description(src[len('<b>MuQuestPT1</b>'):]) if src.startswith('<b>MuQuestPT1</b>') else consumable(src) if src.startswith('<b>MuConsumable1</b>') else translate(src)),flush=True)
  except Exception:print('null',flush=True)

