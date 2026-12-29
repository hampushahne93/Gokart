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
