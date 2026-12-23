# Libellés arabes des paramètres (`metadata.label_ar`)

État au 23/12/2026 (branche `labels-ar`, 0.21.0). Chaîne reprise d'openfisca-tunisia (#557) :
`scripts/libelles_ar.py extraire` → relecture de `scripts/libelles_ar.csv` → `scripts/libelles_ar.py appliquer`.

## Couverture

- 391 paramètres, nœuds et titres de dossiers décrits dans 48 fichiers reçoivent un `label_ar` (contrôle :
  391/391 sur les fichiers YAML). Le CSV compte 387 libellés distincts (391 noms de paramètres) : il
  inclut les 12 titres des `index.yaml` ajoutés par #170.
- Statuts : **14 `valide`**, **373 `provisoire`**.

## Règle des statuts

`valide` seulement quand le libellé *entier* est un terme lu dans une source arabe officielle ou au
glossaire du guide Maroc (`public-policy-guides/morocco/glossaire.yml`, statut `valide`). Un libellé composé
(terme attesté + article, montant, précision) reste `provisoire`, même si tous ses termes sont attestés.
Le CGI arabe 2025 de la DGI est une source valide (décision du 22/12/2026) ; aucun libellé provisoire n'en
reprend un terme entier, la décision ne change donc aucun statut.

Sources lues (corpus `sources-mena/corpus/maroc/`, texte pdftotext ; Code du travail par OCR tesseract) :

| Source | Termes repris |
|---|---|
| BO ar 5167 (loi 65.99, Code du travail), OCR | مدونة الشغل ; العطلة السنوية المؤدى عنها (art. 231) ; الزيادة عن الساعات الإضافية … فيما بين السادسة صباحا والتاسعة ليلا (art. 201) ; التعويض عن الفصل (art. 52-53) ; علاوة الأقدمية (art. 350) ; مندوبو الأجراء |
| CGI ar 2025 (DGI) | واجبات التسجيل / التمبر ; الرسم على عقود التأمين ; رسم السكن ; رسم الخدمات الجماعية ; الرسم المهني ; المساهمة المهنية الموحدة ; نظام المقاول الذاتي ; النتيجة الصافية المبسطة ; الحد الأدنى للضريبة ; الحجز في المنبع ; الدخول العقارية ; رؤوس الأموال المنقولة ; المعاشات والإيرادات العمرية ; السعر الإبرائي ; الحد الأدنى للاستخلاص ; تسليم الوصايا ; الجرد ; الأوراق التجارية القابلة للتداول ; رخص الصيد البري ; جوازات السفر ; البطاقة الرمادية ; حصان بخاري من القوة الجبائية ; إعلانات الإشهار على الشاشة ; إيجار العداد |
| BO ar 7568 bis (LF 2027, TIC) | الضرائب الداخلية على الاستهلاك ; المقدار العيني ; المقدار القيمي ; المبلغ الأدنى للتحصيل ; هيكتولتر من الكحول الصافي ; ثمن البيع للعموم خارج الضريبة على القيمة المضافة |
| BO ar 7253 et 7468 (loi 58.23, ASD) | نظام الدعم الاجتماعي المباشر ; المنحة الشهرية ; الدعم التكميلي عن كل ولد في وضعية إعاقة ; الطفل اليتيم أو المهمل نزيل مؤسسة الرعاية الاجتماعية ; الإعانة الخاصة ; الإعانة الجزافية ; عتبة الاستفادة ; منحة الولادة |
| Dahir 1-72-184 consolidé (adala), recueils CNSS 2024 ar | التعويض عن فقدان الشغل ; التعويضات العائلية ; رواتب الزمانة والشيخوخة ; المتوفى عنهم ; رسم التكوين المهني ; مكتب التكوين المهني وإنعاش الشغل ; القانون-الإطار 09.21 المتعلق بالحماية الاجتماعية |

## Termes douteux (à trancher par un locuteur ou une source)

1. **Droits d'accises** (nœud `accises`) → « رسوم الاستهلاك » : aucun terme lu ; le nœud regroupe la TIC et la
   compensation.
2. **TIC** : le BO 7568 bis dit « الضرائب الداخلية على الاستهلاك » (retenu, `valide`) ; le glossaire du guide
   (`tic`, provisoire) et `vocabulaire-ar.md` disent « الرسوم الداخلية على الاستهلاك » → aligner le guide.
3. **Lettres des tableaux de la TIC** (A-I-a, C, G…) gardées en latin ; le texte arabe numérote avec des lettres
   arabes (tabacs = « ط ») dont la correspondance n'est pas relevée.
4. **Abattement** : « التخفيض » (art. 38, 63, 64, retraite) et « الخصم الجزافي » (art. 60) ; le CGI ar n'a pas
   été lu article par article.
5. **Valeur locative** : « القيمة الإيجارية » ; la loi 47-06 en arabe (non lue) pourrait dire « القيمة الكرائية ».
6. **Taux** : « السعر » pour les impôts (usage du CGI), « النسبة » pour les cotisations et prestations.
7. **Coefficients de la CPU** (art. 40-I, 25 catégories) : intitulés du tableau arabe non lus.
8. **RCAR** : pécule « الرصيد », validation de services « تصحيح الخدمات », allocation de retraite « راتب التقاعد » —
   formes du régime non lues.
9. **Taxe de services communaux, zones** (immeuble, villa, niveaux d'équipement depuis juillet 2025) : texte arabe
   non lu.
10. **Conservation foncière** (décret 2-16-375) : « رسوم المحافظة العقارية », « تقييد حق عيني », « شهادة الملكية » non lus.
11. **Handicap lourd** : « إعاقة عميقة » (le BO 7253 dit « في وضعية إعاقة », sans qualificatif lu).
12. **Taxes locales** (nœud) : « الجبايات المحلية » ; le CGI dit « جبايات الجماعات المحلية ».
13. **TNB** : « الرسم على الأراضي الحضرية غير المبنية » (nom de la loi 47-06, non lu dans le corpus).
14. **Retraites** (nœud) : « التقاعد » (statut « annonce » au vocabulaire du guide).
15. **Récépissé de mise en circulation** : « وصل التسجيل (البطاقة الرمادية) ».
16. **Taux libératoire** : « السعر الإبرائي » (CGI) ; **titres** : « الأوراق المالية » (non lu).
17. **SMAG** rendu par périphrase « الحد الأدنى للأجر في الفلاحة » (les décrets disent « الحد الأدنى القانوني للأجر في
    النشاطات الفلاحية »).

## Reports

- Relecture des 373 libellés provisoires par un locuteur : ticket #173 (lots : nœuds et titres 29, TIC 17,
  CPU 46, enregistrement et timbre 43, reste 238).
- Publication : attendre que json-model accepte `label_ar` (paquet npm) ; sinon le build de
  parameters.ma.tax-benefit.org casse ou ignore ces métadonnées.
- `units.yaml` : `label_ar`/`short_label_ar` (درهم، د.م.) quand json-model les accepte (#170).
