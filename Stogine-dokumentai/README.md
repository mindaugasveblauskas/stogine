# Stoginė su medinėmis gegnėmis

2026-12-16 · [Darbinis „Blender“ modelis](../Stogine-plienine.blend) · [Matmenys ir skaičiavimo įvestys](parametrai.json) · [Objektų ir medžiagų registras](Objektai.csv) · [Kiekiai ir patikrinti matmenys](Kiekiai.json)

Geometrijos eskizas konstruktoriui. Gamybai ir statybai reikalingi patvirtinti konstrukcijų ir jungčių skaičiavimai.

## Peržiūra „Blender“

| Scena | Turinys |
|---|---|
| **01 • Stoginė ir sandėliukas** | Visas surinktas modelis. Stogo OSB, EPDM, sienų OSB, plėvelę, grebėstus ir lenteles galima perjungti atskirai „Outliner“ lange. K 11 kolekcija valdo durų varčią. |
| **02 • Karkasas ir atraminės jungtys** | Kolonos, sijos, gegnės, kampuočiai ir kitos laikančių jungčių detalės. |
| **03 • Sandėliuko stogo ir sienų jungtys** | Penki rodinio sluoksniai nuo atidengto karkaso iki visos sienos atitvaros. Kameros „Mazgas • B2 ir gegnės“, „Mazgas • siena ir durys“ ir „Mazgas • sijos ir kolonos“ skirtos priartintai peržiūrai. |
| **04 • Tolygus sniegas** | 1,28 kN/m² visame stoge. |
| **05 • Sankaupa prie namo** | Bandomoji 1,28–5,00 kN/m² apkrova ir karkaso poslinkiai su vientisomis medinėmis B2 ir B3. |

Stogo sluoksniai yra K 15–17 kolekcijose, sienų sluoksniai K 18–22, tvirtikliai K 23–25. K 23–25 kolekcijose yra 22 sugrupuoti tvirtiklių objektai, suskirstyti pagal atramą, siją arba sieną. Kiekvieno sugrupuoto objekto savybėje „Kiekis“ įrašytas atskirų tvirtiklių skaičius.

## Matmenys

| Dalis | Geometrija, mm |
|---|---|
| Kolonos atviroje stoginėje | F01, F02, F10, F11, F06.2 · tuščiavidurės 120 × 120 × 4 · laisvas įvažiavimo plotis ties B1 ir B4 po 8340 tarp kolonų paviršių |
| Sandėliuko statramsčiai | F03, F04, F05, F06.1, F07, F08 ir F09 · GL28h · 220 × 220, išskyrus F06.1 240 × 240 |
| B1 ir B4 | HE 260 B. Atramų ašys X = 140 ir 8600, tarpatramis 8460. |
| B2 ir B3 | Vientisos GL28h 120 × 200 × 9000. B2 ties Y = 5560, B3 ties Y = 7880. B3 iškyša iki namo pusės 1640 nuo atramos F09 ašies. |
| Bendras stogas | 9080 × 8000, nuolydis 3 %. Kairysis stogo kraštas ties X = −80, kad uždengtų naują sienos apdailą. Viršus ties Y = 0 yra +2730,2. |
| Gegnės ir paklotas | 16 gegnių 60 × 170, 600 tarp ašių, dešinysis kraštinis tarpas 540. Skersiniai po stogo OSB skersinėmis siūlėmis. OSB 22, EPDM 1,2. |
| Sandėliuko sienos | Vidaus OSB 15 → medinis karkasas → priešvėjinė plėvelė 0,5 → vertikalus 25 oro tarpas → horizontalūs 25 grebėstai → vertikalios 21 × 95 lentelės kas 105. |
| Sandėliuko angos ir gabaritai | Durų anga 1200 × 2056. Virš angos iki B2 apačios mažiausiai 12,4 mm nominalioje geometrijoje. Tarpas apima scheminį nelaikantį užpildą ir vietą poslinkiui. Patikrinti durų mazgą ir ilgalaikį įlinkį. Tarp vidaus OSB paviršių 6960 × 2060. Apdaila X = −71,5–7571,5, Y = 5368,5–8071,5. |
| Praėjimas ir kondicionierius | Prie sandėliuko tarp apdailos ir X = 9000 lieka 1428,5. Lauko blokas ties Y = 3430–4490. Nuo jo iki F11 išilgai Y lieka 920, iki F06.2 lieka 1010. |

## Medžiagų registras ir gaminių duomenys

| ID | Modelio prielaidos | Ką nurodyti pagal konkretų gaminį |
|---|---|---|
| M01 | B1 ir B4 HE 260 B, S355 prielaida. Skaičiavime kataloginis I = 14 900 cm⁴ ir 93 kg/m. | Patvirtinti tiekėjo profilį, plieno markę ir apsaugą nuo korozijos. [ArcelorMittal HE profiliai](https://orangebook.arcelormittal.com/index.php/node/16) |
| M02–M04 | Vientisos B2 ir B3 bei gegnės iš GL28h. Sijos po 97,2 kg pagal modelio tankį. Penkių RHS kolonų plienui priskirta S355 prielaida. Stogo OSB/3 22 mm. | Medienos klasės deklaracija pagal EN 14080, drėgnis ir eksploatavimo sąlygos. Patvirtinti tiekėjo 9 m ilgį ir 120 × 200 mm skerspjūvį. Plieno skerspjūvio lentelė, markė ir apsauga nuo korozijos. OSB tankis, pagrindinė kryptis, atrėmimo ir tvirtinimo lentelės. |
| M05 | EPDM 1,2 mm ant OSB. 72,67 m² membranos grynasis plotas šlaite. | Gaminys, klijai, masė su priedais, krašto užbaigimas, gaisrinė klasė ir vėjo kėlimo duomenys. |
| M06–M07 | Vizualios padų ir galvučių plokštelės, inkarai, auselės, gegnių kampuočiai ir medsraigčiai. Ties B2 / F06.2 pavaizduota suvirinta U formos galvutė su dviem kiauryminiais M12 varžtais. Ties B2 / F03, F04, F05, F06.1 ir B3 / F09 pavaizduotos U formos galvutės iš plieninių plokštelių. | Jungčių apkrovos ir standumas, plokštelių bei siūlių gamybiniai matmenys, tvirtiklių ETA ir tinkamumas konkrečioms medžiagoms, pamatų bei inkarų sprendimas. |

B2 / F06.2 galvutės plokštė plane 176 × 156 mm, storis ties sijos ašimi 20 mm, viršaus nuolydis 3 %. Du 176 × 135 × 8 mm šonai sudaro nominalų 120 mm pločio lizdą. Du kiauryminiai M12 išdėstyti kas 100 mm išilgai sijos, 100 mm virš jos apačios ties sijos ašimi. Sankaupos sniego modelyje atramos ULS vertikalioji reakcija 18,89 kN. Tvirtiklių klasė, gamybiniai tarpai, siūlės, RHS sienelė ir inkarai tikrintini pagal jungties apkrovas.

B2 medinių atramų F03, F04, F05 ir F06.1 galvučių atraminės plokštės atitinka statramsčių skerspjūvius. Ties F03, F04 ir F05 jų planas 220 × 220 mm, ties F06.1 – 240 × 240 mm. Plokštės storis ties sijos ašimi 20 mm, viršaus nuolydis 3 %. Sijos 120 mm pločio lizdą sudaro 150 × 115 × 5 mm šonai. Prie statramsčio jungiami išoriniai 150 × 105 × 5 mm šonai. Tvirtikliai pavaizduoti schemiškai.

B3 / F09 galvutės atraminė plokštė plane yra 220 × 220 mm, jos storis ties sijos ašimi 20 mm. Viršus seka 3 % nuolydį. Du 150 × 115 × 5 mm šonai sudaro 120 mm pločio lizdą sijai. Du 150 × 105 × 5 mm išoriniai šonai tvirtinami prie statramsčio. Matmenys ir tvirtikliai pateikti kaip eskizas.
| M08 | OSB/3 15 mm, mediniai sienų statramstukai, priešvėjinė plėvelė, tašeliai, grebėstai ir termomedienos atspalvių lentelės. | Plėvelės eksploatacinių savybių deklaracija, tvirtinimo ir sandarinimo prie angos bei kampų sistema, vėdinimo angų užbaigimas ir lentelių drėgnis. |

Tvirtiklių dydžiai, medienos skerspjūviai, OSB ir membranų storiai yra modelio prielaidos. Modelio kiekių lentelė sumuoja pavaizduotų kūnų tūrius pagal tankio prielaidas. Stogo klijų, EPDM, plėvelės, skardų ir tvirtinimo sistemos deklaruotos masės turi būti įtrauktos į skaičiavimo modelį pagal gaminius. Perskaičiuoti B1–B4, kolonas, gegnes, diafragmą, erdvinius ryšius, jungtis ir pamatų reakcijas pagal šios redakcijos apkrovų perdavimą. Ankstesnės K ir K2 skaičiavimo ataskaitos taikomos savo redakcijoms.

## Preliminari sniego patikra

### Peržiūra ir perskaičiavimas

Scenos 04 ir 05 naudoja tas pačias sijų, kolonų ir gegnių kolekcijas kaip 01–03. Jų geometrija atsinaujina iškart. Sniego rodyklės, apskaičiuoti poslinkiai ir rezultatų tekstas priklauso konkrečiam scenarijui.

- **Karkasas ir apkrovos** rodo susietus modelio objektus su apkrovos rodyklėmis.
- **Skaičiuotos ašys ir įlinkiai** rodo pilkas neapkrautas ašis ir žydras apkrautas ašis. Poslinkiai vaizde padidinti 20 kartų. Skaičiai pateikti tikru masteliu.

Sceną ir jos „View Layer“ pasirink viršutinėje Blender juostoje. Kamera atveriama klavišu **NumPad 0** arba per **View → Cameras → Active Camera**.

1. Pirmą kartą atsidarius failą eik į **Scripting**. „Text Editor“ sąraše pasirink **Sniego scenų valdymas.py** ir spausk **▶ Run Script**. Taip įjungiama komanda ir rezultatų būsenos tikrinimas šiam Blender seansui.
2. Baigęs modelio pakeitimus grįžk į 3D langą ir pasirink **Object Mode**. Paspausk **F3**, įvesk **Perskaičiuoti sniego scenas** ir paspausk **Enter**. Komanda yra ir 3D lango meniu **Object**.
3. Komanda atnaujina abi scenas ir [rezultatų failą](Sniegas.json). Išsaugok Blender failą, kad atnaujintos diagramos liktų faile.

Įjungus valdymą, pasikeitus stebimai geometrijai arba [įvestims](parametrai.json), rodoma žyma **„Rezultatai pasenę“**. Atidarius failą be Python, rodoma **„Patikrinkite būseną“**, kol paleidžiamas valdymo skriptas. Žinomą projekto failą galima atidaryti per Blender **File → Open** su **Trusted Source**, kad valdymas įsijungtų atidarant. [Blender skriptų vykdymo instrukcija](https://docs.blender.org/manual/en/5.0/advanced/scripting/security.html#controlling-script-execution)

Perskaičiavimas nuskaito gegnių, sijų ir kolonų ašis, GL28h skerspjūvius, stogo kontūrą bei OSB ir skersinių geometriją iš atidaryto modelio. Apkrovų koeficientai ir medžiagų savybės imami iš įvesčių. Nagrinėjamos keturios sijų eilės, stačiakampės medinės gegnės ir sijos bei šiame projekte naudojami B1 ir B4 HE 260 B profiliai. Pakeitus schemą taip, kad ji nebeatitiktų šių prielaidų, komanda pateikia klaidą. Iš modelio nuskaityti dydžiai įrašomi į rezultatų failo lauką **modelio_ivestys**. Greta Blender failo turi būti katalogas **Stogine-dokumentai**.

| Rodiklis | Tolygus | Sankaupa |
|---|---:|---:|
| Sniego apkrova 72,64 m² horizontalioje projekcijoje | 93,0 kN | 167,4 kN |
| Didžiausias momentinis vertikalus poslinkis, G08 | 9,6 mm | 13,1 mm |
| B4 didžiausias momentinis vertikalus poslinkis | 9,4 mm | 12,9 mm |
| Didžiausias gegnių lenkimo poreikio ir orientacinio atsparumo santykis | 58 % (G07) | 95 % (G15) |
| B2 didžiausias lenkimo poreikio ir orientacinio atsparumo santykis | 47 % | 81 % |
| B3 didžiausias lenkimo poreikio ir orientacinio atsparumo santykis | 26 % | 74 % |
| B3 iškyšos galo momentinis vertikalus poslinkis | 3,6 mm | 9,8 mm |
| B3 iškyšos momentas virš F09 | 2,9 kN·m | 8,7 kN·m |

Tolygiam scenarijui priimta bandomoji 1,28 kN/m² reikšmė (1,60 × 0,8). Projektines apkrovas reikia patvirtinti konkrečiam objektui. Sankaupos jautrumo scenarijuje 5,00 kN/m² ties namu tiesiškai mažėja iki 1,28 kN/m² per 5,00 m. Faktinės sankaupos apkrovai reikia vietoje patikrintos frontono ir karnizų geometrijos, sniego slinkimo bei taikomos normatyvinės bazės. Tolygus scenarijus yra projekto Eurokodo prielaida. Atskirame STR vienšlaičių stogų metode iki 25° formos koeficientas yra 1. [STR schemos](https://www.e-tar.lt/rs/actualedition/TAR.E5D5DC3C496B/QggipAbUWC/format/ISO_PDF/#page=52) · [JRC schema prie aukštesnio statinio](https://eurocodes.jrc.ec.europa.eu/sites/default/files/2022-06/EN1991_3_Formichi.pdf#page=45)

Skaičiavimas yra tamprus vertikalus sijų modelis. Gegnės ir sijos susietos bendrais vertikaliais poslinkiais, jų posūkiai sankirtose nepriklausomi. Atramų ašyse vertikalus poslinkis lygus nuliui. Modelyje gegnės bei atskiros sijų eilės lenkimui laikomos tęstinėmis. B3 vientisa mediena per F09 perduoda iškyšos momentą. Atramose reikia patikrinti medienos gniuždymą skersai pluošto, jungčių atsparumą ir tvirtinimą prie metalinės kolonos F06.2.

Nuolatinė apkrova apima gegnę ir sijas pagal modelį, OSB, krašto tašą ir skersinius pagal kiekius, taip pat 0,05 kN/m² prielaidą dangai ir priedams. Pakloto apkrova paskirstoma gegnėms per jų juostas. Vertikalaus poslinkio derinys G + S, lenkimo bandymo derinys 1,35G + 1,50S. GL28h orientyrui taikytas 28 × 0,65 / 1,25 = 14,56 MPa atsparumas, kurį reikia tikslinti pagal eksploatavimo klasę ir apkrovos trukmę. [GL28h klasė](https://www.swedishwood.com/siteassets/5-publikationer/pdfer/glulamhandbook2-240508.pdf#page=17) · [Lenkimo stiprio metodika ir koeficientai](https://www.swedishwood.com/siteassets/5-publikationer/pdfer/glulamhandbook2-240508.pdf#page=36)

Pagal šį rezultatą stoginės laikomosios galios patvirtinti negalima. Patvirtinimui reikia galutinių apkrovų, jungčių ir inkarų, plieninių sijų stabilumo, kolonų, OSB pakloto, erdvinių ryšių, pamatų, ilgalaikių poslinkių ir stogo nuolydžio patikrų.

[Įvestys](parametrai.json) · [Rezultatai ir atramų reakcijos](Sniegas.json) · [Skaičiavimo skriptas](sniegas.py) · [Modelio nuskaitymas](sniegas_modelis.py) · [Blender scenų skriptas](sniegas_blender.py). Skaičiavimui naudojamas Blender Python ir NumPy. Scenų peržiūrai pakanka Blender.

## Patikra su „CalculiX“ ir peržiūra „FreeCAD“

Tuos pačius tolygaus sniego ir sankaupos scenarijus perskaičiavo „FreeCAD“ dieginyje esantis „CalculiX CrunchiX 2.23“. Parengti du „FreeCAD“ dokumentai su vietiniais FEM poslinkių rezultatais ir 20 kartų padidintu deformuotų ašių rodiniu. [Tolygus sniegas](CalculiX/Stogine-tolygus.FCStd) · [Sankaupa prie namo](CalculiX/Stogine-sankaupa.FCStd) · [Skaitiniai rezultatai](CalculiX/rezultatai.json)

| Sankaupos rodiklis | Pirminis skaičiavimas | „CalculiX“ |
|---|---:|---:|
| Didžiausias momentinis vertikalus poslinkis, G08 | 13,12 mm | 13,15 mm |
| B3 iškyšos galo poslinkis | 9,76 mm | 9,83 mm |
| B2 lenkimo poreikio ir orientacinio atsparumo santykis | 81,4 % | 80,9 % |
| B3 lenkimo poreikio ir orientacinio atsparumo santykis | 74,4 % | 74,4 % |
| G15 lenkimo poreikio ir orientacinio atsparumo santykis | 94,7 % | 94,4 % |

„CalculiX“ modelis naudoja B32R sijos elementus ir per gegnių bei sijų sankirtas susieja vertikalų poslinkį. Taikytos tos pačios atramų vietos, apkrovos ir tamprumo moduliai. HE 260 B profilio vertikalusis lenkimo standumas atkuriamas ekvivalenčiu stačiakampiu skerspjūviu, o savojo svorio apkrova imama pagal profilio kataloginę masę. Mediena modeliuojama linijiškai tampri su izotropine skersine prielaida. G + S poslinkiai importuoti iš FRD, ULS lenkimo įtempiai išvesti iš „CalculiX“ skerspjūvio momentų. Apkrovų ir vertikalių reakcijų sumos sutampa. Šis palyginimas tikrina sprendinius pagal tą pačią vertikaliojo lenkimo schemą. Faktinių mazgų, įlinkio per ilgą laiką, erdvinio stabilumo ir pamatų patikros lieka atviros. [„FreeCAD FEM“ vadovas](https://freecad.github.io/Website/news/getting-started-with-fem/) · [„CalculiX“ B32R elementas](https://www.dhondt.de/ccx_2.21.pdf#page=119)

Atskirai pateiktos sprendiklio įvestys [tolygiam sniegui](CalculiX/tolygus.inp) ir [sankaupai](CalculiX/sankaupa.inp) bei stiprumo apkrovų deriniai [tolygiam sniegui](CalculiX/tolygus_ULS.inp) ir [sankaupai](CalculiX/sankaupa_ULS.inp). Atlikus geometrijos pakeitimus pirmiausia atnaujink Blender skaičiavimo įvestis komanda **Perskaičiuoti sniego scenas**. Tada iš projekto katalogo paleisk eksportą ir importą į „FreeCAD“:

```sh
/Applications/FreeCAD.app/Contents/Resources/bin/python -B Stogine-dokumentai/sniegas_calculix.py
PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib:/Applications/FreeCAD.app/Contents/Resources/Mod/Fem   /Applications/FreeCAD.app/Contents/Resources/bin/python -B Stogine-dokumentai/sniegas_freecad.py
```

## Modelio patikra

Patikros skriptas atidarytame dabartiniame modelyje tikrina kolonų skirstymą, gegnių ašis, stogo ir sienų sluoksnius, durų angą bei kondicionieriaus vietą. Jis atnaujina objektų ir kiekių registrus.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec Stogine-plienine.blend --python-exit-code 1 --python Stogine-dokumentai/patikra.py
```
