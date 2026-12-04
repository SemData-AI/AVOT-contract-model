# AVOT – avoimet tietotekniikan sopimuspohjat

*[In English below](#avot--open-it-contract-templates)*

AVOT on maksuton, vapaasti käytettävä ja muokattava sopimuspohja IT-toimituksiin ja asiantuntijatyöhön Suomen lain mukaan. Se on tehty erityisesti pk-yrityksille ja freelancereille, jotka haluavat sopia IT-toimeksiannoista selkeästi ilman lisenssimaksuja.
***
## Taustaa
Törmäsin erilaisissa sopimusneuvotteluissa useaan kertaan tekoälyllä rääpäistyihin sopimuksiin. Sopimukset oli huonoja, ne eivät huomioineet oikeita asioita ja ne olivat erittäin epätasapainoisia. Ennenkaikkea ne olivat epäreiluja ja puolueellisia. Tekijät eivät olleet vaivautuneet lukemaan sopimusta kunnolla ja ajan säästämiseksi sälyttivät vastuun tekoälylle.

Tämä toimintamalli aiheuttaa sen, että sopimusta luetaan ja hierotaan tunteja useissa palavereissa - sekä aiheuttaa aivan turhaa säätämistä vaiheessa, jossa ei pitäisi olla mitään vääntämistä vaan tavoite on saada reilu sopimus ja nimet paperiin, jotta päästään tekemään tuottavaa työtä. 

Tässä(kään) kohdassa ei tekoäly kenties säästää kolmannen osapuolen kustannuksia, mutta siirtää vastuun sopimuksesta neuvotteleville ja lisää heidän työkuormaansa.

Ongelmana lienee sekä luontaisessa suomalaisessa piheydessä maksaa kunnollisesta sopimuksesta taholle joka myy tai kirjoittaa sopimuksia ja se että tekoäly kirjoittaa sellaisen sopimuksen jota sinä pyydät. 

Sitä silmällä pitäen loin (tekoälyllä iteroimalla) ilmaisen sopimuspohjan, jonka voit täyttää tekoälyavusteisesti. Ei tietenkään ole pakko käyttää tekoälyä, mutta jos sen kanssa se halutaan muotoilla olisi siihen ainakin kohtuullinen skill.

Sopimuspohjat saa ladata ilmaiseksi ja sisältää yleisimmät ohjeet. Se ei kuitenkaan vastaa ammattilaisen tekemää sopimuspohjaa, eikä sitä ole tarkistettu ammattilaisen toimesta.

Pohjan julkaisun tavoitteena ei ole viedä sopimusjuristien leipää, vaan tarjota kunnollinen sopimusmalli sellaiselle, joka ei muutenkaan ole sopimusjuristin asiakas ja jolla ei todellakaan ole varaa sellaiselle.

Semdata Oy - Antti Winter

***

## Tarkoitus

- **Yksi lomake, muu on valmiina.** Osapuolet täyttävät ja allekirjoittavat vain Sopimuskortin (tai yksittäisessä toimeksiannossa Toimeksiantosopimuksen). Ehdot liitetään sellaisinaan, eikä niiden tekstiä muokata.
- **Oletukset kaikelle.** Jokaisella sovittavalla arvolla (maksuaika, takuu, vastuun yläraja, irtisanomisaika ja niin edelleen) on valmis oletus. Kortin tyhjä rivi tarkoittaa, että oletus on voimassa.
- **Vähemmän luettavaa.** Kun ehdot ovat aina samat, vastapuoli lukee vain kortin: mitä on valittu ja mistä on poikettu.
- **Reilu molemmille.** Ehdot on kirjoitettu terveen järjen, reilun pelin, hyvän liikesuhteen ja pienen toimijan kassavirran varaan. Perustelut ovat selitteessä.
- **Itsenäinen ja avoin.** AVOT on laadittu itsenäisesti. Se ei perustu minkään lisensoidun vakioehtokokoelman tekstiin, eikä mikään järjestö tai viranomainen ole hyväksynyt sitä.

## Sisältö

Jokainen asiakirja on sekä Markdown- (`.md`) että Word-muodossa (`.docx`). Suomenkieliset ovat kansiossa `fi/` ja englanninkieliset kansiossa `en/`. Kohtanumerot ja viitteet (Y1–Y34, A1–A29, H1–H6) ovat samat molemmissa kielissä.

| Suomi (`fi/`) | English (`en/`) | Mikä se on | Mitä sille tehdään |
| --- | --- | --- | --- |
| `01-sopimuskortti` | `01-contract-card` | Lomake: osapuolet, kohde, hinta, valinnat, poikkeamat. Lopussa Toimeksiantokortti. | Täytetään ja allekirjoitetaan |
| `02-yleiset-toimitusehdot` | `02-general-delivery-terms` | Ehdot ohjelmistojen, laitteiden ja palvelujen toimituksiin | Liitetään sellaisenaan |
| `03-asiantuntijapalvelusopimus` | `03-expert-services-agreement` | Ehdot tuntityönä tehtävään konsultointiin ja asiantuntijatyöhön | Liitetään sellaisenaan |
| `04-henkilotietojen-kasittelyn-ehdot` | `04-data-processing-terms` | Henkilötietojen käsittelysopimus (GDPR 28 artikla) | Valitaan kortissa tarvittaessa, liitetään sellaisenaan |
| `05-toimeksiantosopimus` | `05-assignment-agreement` | Kevyt yhden asiakirjan sopimus yksittäiseen toimeksiantoon | Täytetään ja allekirjoitetaan kortin sijasta |
| `06-selite-ja-perustelut` | `06-plain-language-guide` | Selkokielinen selite: mitä ehdoissa sovitaan ja miksi | Luetaan, ei liitetä |
| `07-ohje-englanninkielisen-pohjan-kayttoon` | – | Suomenkielinen ohje englanninkielisen pohjan käyttöön | Luetaan, ei liitetä |

Muut tiedostot:

| Polku | Sisältö |
| --- | --- |
| `.claude/skills/avot-contract/SKILL.md` | Tekoälyn ohjeet sopimuksen täyttämiseen ja muuttamiseen |
| `.claude/skills/avot-contract/fill-model.yaml` | Täyttömalli: jokainen täytettävä kenttä, sen oletus ja käyttäjältä kysyttävä kysymys |
| `scripts/avot.py` | Apuskripti: Word- ja PDF-tiedostojen muodostus, käyttöohjeen poisto, tarkistus. Ei kirjoita sopimuksia pohjakansioihin eikä korvaa olemassa olevaa tiedostoa ilman `--force`-valitsinta. |
| `contracts/` | Täytettyjen sopimusten oletuskansio. Kansio on `.gitignore`ssa, jotta omat sopimuksesi eivät päädy julkiseen repoon. Voit valita tallennuspaikaksi myös minkä tahansa muun kansion. |

## Käyttö

### Tapa 1: tekoälyn kanssa (VS Code + Claude Code)

1. Kloonaa repo ja avaa se VS Codessa:
   ```
   git clone https://github.com/SemData-AI/AVOT-contract-model.git
   code AVOT-contract-model
   ```
2. Käynnistä Claude Code repon juuressa. Skill `avot-contract` latautuu automaattisesti kansiosta `.claude/skills/`.
3. Pyydä esimerkiksi: *"Tee uusi AVOT-sopimus"* tai kutsu skilliä suoraan komennolla `/avot-contract`.
4. Tekoäly kysyy täyttömallin mukaiset tiedot vaiheittain: kieli ja sopimustyyppi, osapuolet, kohde ja hinta, oletuksista poikkeavat arvot, henkilötietojen käsittelyn kuvaus ja muut poikkeamat. Se näyttää yhteenvedon ennen kuin kirjoittaa mitään.
5. Tekoäly kysyy, minne sopimus tallennetaan: oletuskansioon `contracts/` tai itse valitsemaasi kansioon. Valmis paketti syntyy sinne omaan alikansioonsa, joka nimetään osapuolten ja päivän mukaan (`<tilaaja>-<toimittaja>-<päivä>/`), jotta kaikki sopimukset pysyvät yhdessä paikassa ja löytyvät helposti: täytetty kortti, valitut ehdot ilman käyttöohjetta, `answers.yaml` sekä Word- ja PDF-versiot. Pohjakansioiden `fi/` ja `en/` tiedostoja ei muuteta eikä olemassa olevia tiedostoja korvata kysymättä.
6. Muutokset tehdään samalla tavalla: *"Muuta sopimuksen X maksuajaksi 21 päivää"*. Tekoäly ei muuta ehtojen tekstiä, vaan kirjaa muutokset korttiin.

Tiedostojen muodostamiseen tarvitaan vain Python 3. Word-tiedostot syntyvät ilman muita ohjelmia; pandocia, Wordia tai LibreOfficea ei tarvita. PDF-tiedostoihin tarvitaan yksi pieni Python-kirjasto, [ReportLab](https://pypi.org/project/reportlab/) (`python -m pip install --user reportlab`). Jos se puuttuu, tekoäly kertoo, mikä se on, ja kysyy luvan sen asentamiseen. Skill ja skripti toimivat Windowsissa, macOS:ssä ja Linuxissa. macOS:ssä ja Linuxissa komento on yleensä `python3`.

### Tapa 2: käsin

1. Valitse kieli ja avaa `01-sopimuskortti.docx` (tai `05-toimeksiantosopimus.docx`, jos kyse on yhdestä toimeksiannosta).
2. Täytä osapuolet, sovellettavat ehdot, kohde ja hinta.
3. Käy arvotaulukot läpi ja kirjoita uusi arvo vain riveille, joilla poikkeat oletuksesta.
4. Kirjaa muut muutokset Poikkeamat-kohtaan ja yksilöi ehtokohta. Ehtojen tekstiä ei muokata.
5. Poista jokaisesta asiakirjasta osio "Käyttöohje" (rivistä "Poistettava osio alkaa" riviin "Poistettava osio päättyy").
6. Liitä valitut ehdot korttiin ja allekirjoittakaa kortti.

Aloita lukemalla `fi/06-selite-ja-perustelut`.

### Pohjien muokkaaminen

Pohjia saa muokata vapaasti. Muokkaa `.md`-tiedostoja ja aja sen jälkeen:

```
python scripts/avot.py check             # viitteet, kortin rivit ja kohtanumerointi täsmäävät
python scripts/avot.py build-templates   # muodostaa .docx-tiedostot uudelleen
```

Jos muutat oletusarvoa, muuta se ehtotekstiin, korttiin ja tiedostoon `fill-model.yaml` molemmilla kielillä.

## Vastuuvapauslauseke

**AVOT-sopimuspohjat ja kaikki tämän repositorion sisältö tarjotaan sellaisenaan, ilman mitään nimenomaista tai hiljaista takuuta.**

- Sisältö ei ole oikeudellista neuvontaa eikä korvaa juristin apua. Juristi ei ole tarkastanut pohjia.
- Laatija ja repositorion ylläpitäjät eivät vastaa pohjien sisällöstä, virheettömyydestä, ajantasaisuudesta, lainmukaisuudesta tai soveltuvuudesta mihinkään tarkoitukseen.
- Laatija ja ylläpitäjät eivät vastaa mistään välittömästä tai välillisestä vahingosta, menetyksestä, kustannuksesta tai riidasta, joka aiheutuu pohjien, niiden osien, täyttömallin, skillin tai skriptien käytöstä tai käyttämättä jättämisestä.
- Tekoälyn täyttämä tai muokkaama sopimus voi sisältää virheitä. Tekoälyn tuottamasta sisällöstä ei vastaa kukaan muu kuin sopimuksen käyttäjä.
- Jokainen käyttäjä vastaa itse oman sopimuksensa sisällöstä ja siitä, että se sopii hänen tilanteeseensa.

## Lisenssi: public domain (CC0 1.0)

Tämän repositorion koko sisältö – sopimuspohjat, ohjeet, täyttömalli, skill ja skriptit – on luovutettu vapaaseen yleiseen käyttöön (public domain) **Creative Commons CC0 1.0 Universal** -luopumisilmoituksella. Laatija luopuu kaikista tekijänoikeuksistaan ja lähioikeuksistaan sisältöön niin laajasti kuin laki sallii.

Sisältöä saa kopioida, muokata, levittää ja käyttää mihin tahansa tarkoitukseen, myös kaupalliseen, ilman lupaa, korvausta tai lähdemainintaa.

Luopumisilmoituksen teksti: <https://creativecommons.org/publicdomain/zero/1.0/deed.fi> · tiedosto [`LICENSE`](LICENSE).

---

# AVOT – open IT contract templates

AVOT is a free contract template family for IT deliveries and expert work under Finnish law, free to use and to modify. It is made for small companies and freelancers who want to agree on IT work clearly and without licence fees. The name comes from the Finnish words for open information technology contract templates.

## Purpose

- **One form, the rest is ready.** The parties fill in and sign only the Contract Card (or, for a single assignment, the Assignment Agreement). The terms are attached as they are and their text is not edited.
- **A default for everything.** Every negotiable value (payment term, warranty, liability cap, notice period and so on) has a ready default. An empty row in the card means the default applies.
- **Less to read.** Because the terms are always the same, the other party reads only the card: what has been chosen and what has been deviated from.
- **Fair to both.** The terms are built on common sense, fair play, a good business relationship and the cash flow of the small business. The reasons are in the guide.
- **Independent and open.** AVOT is independently drafted. It is not based on the text of any licensed set of standard terms, and no association or authority has approved it.

## Contents

Every document is provided as Markdown (`.md`) and Word (`.docx`). The Finnish versions are in `fi/`, the English versions in `en/`. Clause numbers and reference codes (Y1–Y34, A1–A29, H1–H6) are the same in both languages. When the English version is used, the English text prevails. See the table in the Finnish section above for the file list.

## How to use

### With AI (VS Code + Claude Code)

1. Clone the repository and open it in VS Code.
2. Start Claude Code in the repository root. The `avot-contract` skill loads from `.claude/skills/`.
3. Ask, for example, *"Make a new AVOT contract"*, or call the skill with `/avot-contract`.
4. The AI asks for the values in stages, following `fill-model.yaml`: language and contract type, parties, subject and price, values that differ from the defaults, the description of personal data processing, and other deviations. It shows a summary before writing anything.
5. The AI asks where to save the contract: the default `contracts/` folder or a folder of your choice. The finished package is written there, in a subfolder of its own named after the parties and the date (`<customer>-<supplier>-<date>/`), so that all contracts stay in one place and are easy to find: the filled card, the chosen terms without usage notes, `answers.yaml`, and Word and PDF versions. The template files in `fi/` and `en/` are never changed, and existing files are not replaced without asking.
6. Changes work the same way. The AI never edits the text of the terms; changes go into the card.

The output needs only Python 3. Word files are written without any other program: no pandoc, Word or LibreOffice. PDF files need one small Python package, [ReportLab](https://pypi.org/project/reportlab/) (`python -m pip install --user reportlab`). If it is missing, the AI explains what it is and asks for permission to install it. The skill and the script work on Windows, macOS and Linux. On macOS and Linux the command is usually `python3`. The `contracts/` folder is git-ignored so that your own contracts do not end up in a public repository.

### By hand

Open `en/01-contract-card.docx` (or `en/05-assignment-agreement.docx` for a single assignment), fill it in, write new values only where you deviate from a default, enter other changes in the Deviations section, delete the "Usage notes" section from every document, attach the chosen terms and sign the card. Start by reading `en/06-plain-language-guide`.

## Disclaimer

**The AVOT contract templates and everything in this repository are provided as is, without any express or implied warranty.**

- The content is not legal advice and does not replace a lawyer. The templates have not been reviewed by a lawyer, and the English translation has not been checked by a legal translator.
- The author and the maintainers of the repository accept no liability for the content of the templates or for whether they are free of errors, up to date, lawful or fit for any purpose.
- The author and the maintainers are not liable for any direct or indirect damage, loss, cost or dispute arising from the use of, or the failure to use, the templates, any part of them, the fill model, the skill or the scripts.
- A contract filled in or changed by AI may contain errors. Responsibility for AI-generated content lies with the user of the contract alone.
- Every user is responsible for the content of their own contract and for its suitability for their situation.

## Licence: public domain (CC0 1.0)

The entire content of this repository – templates, guides, fill model, skill and scripts – is dedicated to the public domain under the **Creative Commons CC0 1.0 Universal** dedication. The author waives all copyright and related rights in the content to the fullest extent permitted by law.

The content may be copied, modified, distributed and used for any purpose, including commercial purposes, without permission, payment or attribution.

Text of the dedication: <https://creativecommons.org/publicdomain/zero/1.0/> · file [`LICENSE`](LICENSE).
