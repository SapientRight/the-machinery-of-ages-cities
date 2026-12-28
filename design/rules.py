"""Writes tiers, styles and block ageing. Run from the project folder."""
import json
from pathlib import Path
D=Path('tmoa-mods/cities/src/main/resources/data/tmoa_cities/cities')
def w(kind,name,o):
    p=D/kind/f'{name}.json'; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(o,indent=2)+'\n',encoding='utf-8')
T=lambda n,**k:w('tier',n,k)
T('village',basements=0.15,rank=0,radius=62,weight=43,road_width=5,threat=8,abandoned=0.68,ruin=0.8,spawners=0.05,loot=0.35,empty_containers=0.35,max_unevenness=12,poorest=0,richest=0.3,services=[])
T('town',basements=0.25,rank=1,radius=88,weight=27,road_width=7,threat=16,abandoned=1,ruin=0.85,spawners=0.15,loot=0.32,empty_containers=0.35,max_unevenness=15,poorest=0.1,richest=0.5,services=['school','police','pharmacy','clinic','gas_station',dict(role='diner',since='1.4.0')])
T('small',basements=0.35,rank=2,radius=144,weight=10,road_width=9,threat=26,abandoned=1,ruin=0.85,spawners=0.28,loot=0.3,empty_containers=0.35,max_unevenness=19,poorest=0.1,richest=0.65,services=['school','police','pharmacy','hospital','fire_station','supermarket','gas_station','restaurant','hardware_store','bank'])
T('medium',basements=0.45,rank=3,radius=212,weight=11,road_width=11,threat=36,abandoned=1,ruin=0.85,spawners=0.4,loot=0.28,empty_containers=0.35,max_unevenness=24,poorest=0.2,richest=0.8,services=['school','school','police','pharmacy','pharmacy','hospital','fire_station','supermarket']+['gas_station']*2+['restaurant']*2+['hardware_store','bank',dict(role='furniture_shop',since='1.4.0')])
T('large',basements=0.55,rank=4,radius=292,weight=6,road_width=13,threat=48,abandoned=1,ruin=0.85,spawners=0.5,loot=0.27,empty_containers=0.35,max_unevenness=30,poorest=0.35,richest=1,services=['school','school','police','police','pharmacy','pharmacy','pharmacy','hospital','fire_station','supermarket','supermarket','mall']+['gas_station']*3+['restaurant']*3+['hardware_store']*2+['bank']*2+[dict(role='furniture_shop',since='1.4.0')])
T('mega',basements=0.6,rank=5,radius=426,weight=3,road_width=15,threat=60,abandoned=1,ruin=0.85,spawners=0.3,loot=0.12,empty_containers=0.35,max_unevenness=38,poorest=0.7,richest=1,services=['school']*4+['police']*3+['pharmacy']*5+[dict(role='hospital',until='1.4.0'),dict(role='mega_hospital',since='1.4.0'),'hospital']+['fire_station']*2+['supermarket']*3+['mall']+['gas_station']*5+['restaurant']*6+['hardware_store']*3+['bank']*3+[dict(role='furniture_shop',since='1.4.0'),dict(role='courthouse',since='1.4.0')])
asphalt=['tfmg:asphalt','minecraft:gray_concrete','minecraft:cobbled_deepslate','minecraft:gravel']
pave=['minecraft:smooth_stone','minecraft:andesite','minecraft:stone','minecraft:cracked_stone_bricks']
curb=['tfmg:concrete','minecraft:stone_bricks']
grass=['minecraft:grass_block','minecraft:coarse_dirt','minecraft:grass_block']
sand=['minecraft:sand','minecraft:coarse_dirt','minecraft:sandstone']
back=['minecraft:grass_block','minecraft:coarse_dirt','minecraft:gravel','tfmg:concrete']
base=dict(road=asphalt,walk=pave,curb=curb,yard=grass,line='minecraft:white_concrete',lamp_post='minecraft:polished_deepslate_wall',lamp='minecraft:white_stained_glass',quay=['minecraft:stone_bricks','minecraft:cracked_stone_bricks','minecraft:mossy_stone_bricks'])
def S(name,tiers,climates,**k): w('style',name,{'tiers':tiers,'climates':climates,**base,**k})
dirt=['minecraft:dirt_path','minecraft:gravel','minecraft:coarse_dirt']
ham=dict(street=5,avenue=7,avenue_every=4,sidewalk=0,gap=4,setback=2,blocks=[38,42,46],parks=0.05,parking=0,plazas=0,empty=0.06,landmarks=0.1,line='minecraft:coarse_dirt',cars=0.06,trees=0.5,lamps=0.0,road=dirt)
S('hamlet_plains',['village'],['temperate','*'],**ham)
S('hamlet_desert',['village'],['desert','badlands'],**{**ham,'road':['minecraft:coarse_dirt','minecraft:sandstone','minecraft:gravel'],'yard':sand,'trees':0.2})
S('hamlet_cold',['village'],['taiga','snow'],**{**ham,'tree':'spruce'})
S('hamlet_warm',['village'],['savanna'],**{**ham,'tree':'acacia','trees':0.3})
S('hamlet_wet',['village'],['jungle','swamp'],**{**ham,'tree':'jungle','trees':0.8})
town=dict(street=7,avenue=13,avenue_every=3,sidewalk=2,gap=3,setback=2,blocks=[44,48],parks=0.02,parking=0.04,plazas=0,empty=0.02,landmarks=0.12,cars=0.22,trees=0.5,lamps=0.45)
S('town_frontier',['town'],['desert','badlands'],**{**town,'street':8,'avenue':17,'sidewalk':2,'gap':0,'setback':0,'road':['minecraft:coarse_dirt','minecraft:packed_mud','minecraft:gravel'],'walk':['minecraft:spruce_planks','minecraft:stripped_spruce_wood','minecraft:oak_planks'],'curb':['minecraft:spruce_planks'],'yard':sand,'trees':0.12,'lamps':0.25,'cars':0.12,'line':'minecraft:coarse_dirt','lamp_post':'minecraft:spruce_fence','lamp':'minecraft:lantern[hanging=true]'})
S('town_heartland',['town'],['temperate','*'],**town)
S('town_timber',['town'],['taiga','snow'],**{**town,'tree':'spruce'})
S('town_savanna',['town'],['savanna'],**{**town,'trees':0.25,'yard':['minecraft:coarse_dirt','minecraft:grass_block','minecraft:packed_mud']})
S('town_bayou',['town'],['jungle','swamp'],**{**town,'gap':5,'trees':0.8})
small=dict(street=9,avenue=15,avenue_every=3,sidewalk=2,gap=0,blocks=[44,48],parks=0.07,parking=0.06,plazas=0.04,empty=0.03,landmarks=0.12,cars=0.32,trees=0.45,lamps=0.6,yard=back)
S('small_aegean',['small'],['temperate','savanna'],**small)
S('small_nordic',['small'],['taiga','snow'],**{**small,'gap':3,'setback':1})
S('small_rosewood',['small'],['temperate','taiga','*'],**{**small,'trees':0.7})
med=dict(street=11,avenue=17,avenue_every=3,sidewalk=3,gap=0,blocks=[46,48],parks=0.06,parking=0.05,plazas=0.04,empty=0.02,landmarks=0.16,cars=0.36,trees=0.4,lamps=0.7,yard=back)
S('medium_eixample',['medium'],['temperate','savanna','desert'],**{**med,'chamfer':6,'trees':0.6})
S('medium_harbour',['medium'],['temperate','swamp','jungle','*'],**{**med,'water_width':18,'water_after':1,'water_repeats':True})
S('medium_motor',['medium'],['temperate','taiga','snow'],**{**med,'empty':0.12,'parking':0.12})
large=dict(street=11,avenue=19,avenue_every=3,sidewalk=3,gap=0,blocks=[46,48],parks=0.05,parking=0.03,plazas=0.05,empty=0.01,landmarks=0.2,cars=0.42,trees=0.35,lamps=0.8,yard=back)
S('large_neon',['large'],['temperate','jungle','swamp'],**{**large,'street':8,'sidewalk':2,'blocks':[36,44,46],'landmarks':0.1})
S('large_lakeshore',['large'],['temperate','taiga','snow','*'],**{**large,'water_width':44,'water_after':2})
S('large_dune',['large'],['desert','badlands','savanna'],**{**large,'avenue':23,'street':13,'yard':sand,'trees':0.25,'landmarks':0.3})
S('mega_strait',['mega'],['*'],**{**large,'street':11,'avenue':21,'blocks':[46,48],'water_width':96,'water_after':2,'water_chance':0.33,'cores':[[0,0],[285,40]],'landmarks':0.38,'cars':0.5})
w('ageing','default',{'minecraft:stone_bricks':['minecraft:mossy_stone_bricks','minecraft:cracked_stone_bricks'],'minecraft:bricks':['minecraft:granite','minecraft:brown_terracotta','minecraft:cracked_nether_bricks'][:2],
'tfmg:concrete':['minecraft:andesite','minecraft:light_gray_concrete','minecraft:dead_brain_coral_block'][:2],'minecraft:white_concrete':['minecraft:diorite','minecraft:calcite','minecraft:light_gray_concrete'],
'minecraft:light_gray_concrete':['minecraft:andesite','minecraft:stone'],'minecraft:gray_concrete':['minecraft:cobbled_deepslate','minecraft:tuff'],'minecraft:smooth_stone':['minecraft:stone','minecraft:cobblestone'],
'minecraft:quartz_block':['minecraft:diorite','minecraft:calcite'],'minecraft:smooth_quartz':['minecraft:diorite','minecraft:calcite'],'minecraft:oak_planks':['minecraft:stripped_oak_wood'],'minecraft:spruce_planks':['minecraft:stripped_spruce_wood'],
'minecraft:cobblestone':['minecraft:mossy_cobblestone'],'i_architecture:metal_plate_block':['i_architecture:rusted_metal_plate_block'],'i_architecture:iron_sheetmetal':['i_architecture:rusted_iron_sheetmetal','i_architecture:slightly_rusted_iron_sheetmetal']})