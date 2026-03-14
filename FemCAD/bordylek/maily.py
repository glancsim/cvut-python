import re
from collections import OrderedDict

# Text z obrázku
text = "hergl.roman@keramet.czpeter.monos@bauder.skadam@adamswelding.netartbuildingkacper@gmail.comcoban@cmodular.nlcontact@hashtagmetal.rodamian.zwardon@planlux.pldamian.zwardon@planlux.pldariush.kh73@gmail.comdipak.thakare@v10x.comjiri.topic@histruct.comsofi.hlavackova@gmail.comrichard.vondracek@gmail.com1.filipvanek@gmail.compodzimekuba@seznam.czdaniel.albunni@gmail.comemin@idealmod.comfilip.klus@bednar.comfiras.kassem@newfabksa.comgabriel.darstaru@metigla.roguido@dachdeckerei-quetsch.comhallgrimur@byko.ischris@steelframestructures.co.ukilcik@halovesystemy.czinfo@strechyeverest.czjacek@stal-tech.pljan.jurik@steel-hall.czjflavin@steel.iejflavin@steel.iejohanna@onbbouw.nljohn@johanssonplat.sejonathan@dynamicgrain.comjoshualware@gmail.comjungmann@fous.czkarl@cmo.askatrinayuvega@gmail.comkent@nordprofil.sekoncel@eureko.orgkonstrukcjespawane@gmail.comkristofer@olly.eelars@inter-silo.comliam.spilberg@hallgruppen.dkkartasholeksandr@gmail.comrichard.vondracek@histruct.comtumamatous@gmail.commanuel@stalart.esmartin.skorepa@desmo.czmeszaros.peter@sintegroup.humjlopezregalon@gmail.commonika.vietz@ernst-hoebel.demucio55223@gmail.comndeegan@steel.ienick@marvulli.comnykl@stavinvest.czoabreu@sweetmfg.compaul@qorecon.compavel.protiva@strechycomax.czpavel.protiva@strechycomax.czpedrogonzalez@ifitec.netpekka.roivio@weckmansteel.fipekka.roivio@weckmansteel.fipopdenis1225@yahoo.comrh@gladbolig.norichard@shufflebottom.co.ukromet@solarstone.comsaulius@borga.ltsebastian.pachman@smart-module.czservice@wille-solar.desofi.hlavackova@gmail.comsolta@aliaz.cztarik@opalcelik.comtarik@opalcelik.comvasulka@proex2000.czveronika.sladkova@ab-cont.czzavadil@zrup.cz"
# Extrakce všech emailových adres
emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)

# Získání unikátních emailů (zachování pořadí prvního výskytu)
unikatni_emaily = list(OrderedDict.fromkeys(emails))

# Výpis
print("Unikátní emailové adresy:")
print("="*50)
for i, email in enumerate(unikatni_emaily, 1):
    print(f"{i}. {email}")
print("="*50)
print(f"Celkem unikátních emailů: {len(unikatni_emaily)}")
print(f"Celkem všech emailů (s duplikáty): {len(emails)}")

# Uložení do souboru
with open('./unikatni_emaily.txt', 'w', encoding='utf-8') as f:
    for email in unikatni_emaily:
        f.write(email + '\n')

print("\n✓ Uloženo do souboru: unikatni_emaily.txt")