# Герои сезона: задание для тредов
Сериал «Сорок тысяч лет культивации», вертикаль 1080×1920. Герои рисуются кодом (canvas) на сетке 270×480, движок готов и проверен: тело, походка, удары, камера, волосы с весом. Не хватает внешности новых героев. Ты рисуешь свою группу и кладёшь готовый файл в `/mnt/project-files/season-1/heroes/`.

## Старт
1. `mkdir -p /home/user && tar xzf /mnt/project-files/season-1/heroes-kit/heroes-kit.tar.gz -C /home/user` распакует `/home/user/season/{scenes,h,lib}`. Пути в скриптах жёсткие, держи именно этот.
2. Playwright: `/opt/node22/lib/node_modules/playwright` и Chromium в облаке уже есть. Проверка: `cd /home/user/season/h && node hero.mjs helian /tmp/x.png`, потом посмотри картинку. Так выглядит планка: рядом поставь `liyao`.
3. Прочитай описание своих героев в `/mnt/project-files/season-1/season.md` (раздел «Герои») и код: `scenes/_body.js` (BUILD, TOP), `_cast_k.js`, `_cast6.js` (готовые герои master и helian, образец качества), `_head.js` (EMO, WEAR, MARK, BEARD), `_rig2.js` (figure2, head2, headBack, figureBack, leg2, FOOT2), `_hair2.js` (HAIR2.liyao, образец волос), `_rig.js` (cut, spl, seg, cel, crease, ramp, tube, at, line).

## Что сдавать
Один файл `_he_<группа>.js` (группы: a, b): `"use strict";` и дальше только `Object.assign(CAST, {...})`, `Object.assign(HAIR2, {...})`, `Object.assign(TOP, {...})`, `Object.assign(WEAR, …)`, `MARK.x = …`, `BEARD.x = …`, `FOOT2.x = …`. Файл уже подключён в `scenes/stage.html` (пустышка). Имена новых рубашек, шапок и причёсок пиши с именем героя, чтобы группы не затёрли друг друга. Клади файл в `/mnt/project-files/season-1/heroes/` после КАЖДОГО готового героя (сборка забирает по ходу), рядом лист `h_<id>.png` от hero.mjs.

## Герой = запись в CAST
`{ name, B, skin: SKIN("#…"), seed, jaw, hair2: "id", hair: {style:"none", r: ramp(..)}, eyes: {iris, size, shape:"narrow"}, brows: {thick, c}, marks: [], wear: [], beard, top: {k, r, …}, bottom: {r, tuck, pocket, loose, wide, stripe(c,{hip,k,ft,near,r,L,m})}, shoes: {k:"boot|wrap|shoe|bare", r, sole, sock, over, w}, size, headk, temper, bounce, … }`
- `B` телосложение: возьми BUILD.* и поправь поля (`{...BUILD.strong, shN:-96, …}`): shN/shF плечи (x), shY их высота, wa* талия, hi* бёдра, neckW шея, head [x,y], up/fo рука, th/sn нога, aw/lw толщина руки и ноги, hs кисти и ступни. Рост задаёт `size` (Ли Яо = 1).
- `hair2`: имя в HAIR2: `pal` (out,line,deep,dark,base,mid,hi,spec), `cap` (шапка волос на черепе), `locks` по слоям: back, crown, low, side, bangs, tail (хвост), fall (падает на грудь поверх одежды), beard, mous. У пряди `p` 4 точки от корня, `w` ширина, `b` выпуклость, `h` блик, `l` свобода. Длинные пряди сами двигаются медленнее. Ещё: `knot(H_,f,N)` узел/пучок/шпилька, `tie`, `inCap`, `behind(c,H_,N,q,hsw,strap)` вид сзади, `nape`, `pal2` и `beardCap` для бороды, `browsOver:1`. Координаты головы: центр черепа 0,0, подбородок y=50, глаза y≈8, нос x≈29, лицо смотрит вправо.
- Крючки: `face2(c,E,t,{Y,Q,jaw})` краска на лице под чертами (грим, маска); `WEAR.имя=(c,w,t,sway,o)` вещи поверх лица (очки, маска, парик, шлем), Y и Q поворот и наклон головы (сдвиг черты примерно Y*3, Q*2); `noarm:"R"|"L"` нет руки, пустой рукав узлом рисуется сам; `armItem(c,z,q)`, `legItem(c,{hip,k,ft,near,rot,fx})` вещь на руке или ноге (бинты, бубенцы); `cape(c,B,t,br,sw)` за спиной; `chest(B,br,t,sw)` поверх одежды (знак, кулон, тетрадка на цепочке); `backItem(t,sw)`; `bigear`, `noear`, `nonose`, `noeyes`, `nomouth`; `face2`+`noeyes` для доспеха.
- Своя одежда: `TOP.имя=(c,B,t,br,sw)=>{…; TORSO=[body]}` (как uniform в `_cast6.js`), `TOP.имяFront` поверх рук, `top.back2=(c,B,t,br,sw)` рисунок спины, длинное (ниже колен) `top.long:1`, `top.hem`. Рисуй только функциями cut, spl, seg, crease, blot, at, circP, line, cel, g.fill, g.fillRect(x,y,w,h): движок сам переписывает их так, чтобы ткань гнулась вместе с телом. Внутри этих функций не заводи локальных имён cut/spl/seg/at.
- Движения характера: `temper` (мягче или жёстче пружины, большой = медленный), `bounce: 0.6..1` (не стоит на месте).

## Правила картинки
- Как в готовых героях: контур, две-три ступени тени, холодный свет. НЕТ жёлтого и золотого вообще. Красный только акцентом там, где назван в season.md. Кожа чуть холодная.
- Силуэт узнаётся на общем плане, где герой ростом 150 точек сетки: одна крупная деталь важнее десяти мелких.
- Лица разные: форма глаз, брови, нос, челюсть, возраст (MARK.wrinkle, свои складки). Старик не Ли Яо с белыми волосами. Женщины не мужчины с длинными волосами: `fem:1`, узкие плечи, другие бёдра.
- Волосы: крупные массы и тонкие концы, живые пряди (не шлем), сзади тоже волосы.
- Правая рука героя ближняя, когда он смотрит вправо. Знак, пустой рукав, нитка должны остаться на той же стороне тела при повороте: проверь клетки 3/4, left, back.

## Проверка каждого героя
`node hero.mjs <id> /tmp/h_<id>.png` (24 клетки: стороны, настроения, шаг, удар, лёжа). Смотри глазами, правь, пока ничего не торчит и не рвётся. Отдельные кадры: `node st.mjs p.json out.png 0.5,1.0,1.5 3 480` (p.json: `{"place":"bridge","cam":"close:id","cast":[{"id":"…","x":135,"dir":1,"pose":"say2","emo":"angry"}]}`), несколько вариантов: `cells.mjs`. Позы и приёмы перечислены в `_moves.js`, настроения в EMO.

## Группы
**A (`_he_a.js`), в этом порядке:** wei_te; sun_biao; clown (Пэн Хай в маске) и peng_hai (без маски); anchor и anchor_mask (в полумаске); old_man; aunt_mei (тётя Мэй, соседка: полная, за 50, платок, фартук) и umbrella (прохожий с зонтом, 2–3); waiter (официант дорогого ресторана, 2); guide и child (6); новые причёски HAIR2 для gang_a, gang_b, gang_c, pupil_a, pupil_b (сами герои есть; у gang_a капюшон, ему нужна только спина).
**B (`_he_b.js`), в этом порядке:** ding_lingdang; zheng_dongming; xie_tingxian; director (парик отдельной вещью WEAR.wig_director с параметром цвета и вариантом без парика `director_bald`); headmistress; examiner; veteran; conductor; engineer; armor; father (огромная чёрная фигура со спины: широкие плечи, высокий ворот, перстень с треснувшим красным камнем; нужен силуэт для тени на стене).
Ли Яо и его варианты, Хэлиана, мастера и зверя рисует сборка.

Когда группа готова, напиши координатору одной строкой, что лежит в папке. Никаких вопросов пользователю: сомнения решай сам по season.md.
