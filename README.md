# Gokart

Gokart och bilar i 3D på riktiga banor: Gelleråsen, Mantorp Park, Rudskogen, Linköping, Kalmar och Örebro. Kör mot bottar, mot klockan eller med upp till tolv spelare online.

Elva bilar går att trimma i garaget: drivning fram, bak eller på alla hjul, effekt, fjädring, däck, diffspärr, bromsar och mycket mer. Bilarna och deras namn är påhittade.

## Lägg ut på Render
- Web Service, språk **Node**
- Build Command: `npm install`
- Start Command: `npm start`

## Ändra i spelet
Koden ligger i `src/`. Kör `npm run bundle` efter ändringar och `npm test` för att testa. Gokartens modell byggs i Blender med `tools/modell/` och bilarna med `tools/bilar/`. Bilarnas data och gränser finns i `src/bilar.js`, fysiken i `src/bilfysik.js`.

Kartdata: © OpenStreetMaps bidragsgivare (ODbL). Höjddata: Terrain Tiles på AWS. Figurer: Microsoft Rocketbox (MIT, se LICENS-Rocketbox.txt). Träd: EZ-Tree (MIT).
Hemgjort spel utan koppling till banorna eller klubbarna.

## Topplista

Snabbaste varvet och snabbaste tre varven i rad sparas för varje bana i en Postgres-databas, till exempel Neon. Lägg databasens adress i miljövariabeln `DATABASE_URL` på Render. Tabellen skapas av sig själv. Utan variabeln fungerar spelet som vanligt men utan topplista.

`TEST_DATABASE_URL=postgres://... npm test` provar även topplistan.

## Regler

Den som genar över gräset får först en varning, sedan gul flagg och tredje gången svart flagg, då motorn stängs av i tre sekunder. Därefter börjar räkningen om. Ett varv där man genat räknas inte på topplistan.

## Egna banor

Banor ritade i Banbyggaren (`tools/editor`) läggs in med `node tools/editor/lagg.mjs ritning.json id "Beskrivning"` och sedan `node tools/kontur.mjs && node tools/bygg.mjs`.
