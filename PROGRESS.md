# Production log

## M0 in progress

Read the entire brief, research 00–07, the reference index and the project record. Inspected motion samples from all ten requested MP4s and representative stills. Blender 4.5 is installed. Fresh local Git history on first-flight. Remote already exists and its published branch must be left alone. Created an original fictional portrait as UV input, separate from the final 3D head.

Next: validate the mechanical contract, integrate the three authoring tracks, render matched style and portrait comparisons, run independent visual review. M1 follows without a sign-off wait. No site deployment.

Local session resume: read PROMPT.md, PROGRESS.md and PLAN.md before continuing, then DECISIONS.md and art/CONTRACT.md. Temporary QA and private comparison frames belong in Niepotrzebne.

## Local live review

The requested constant URL is http://localhost:5177/ (npm run dev, Vite, 127.0.0.1). Keep it working while advancing to gameplay. The in-progress GLB viewer shows the real exports, plus the source portrait and helmet render. New exports register automatically. A private local panel collects optional star ratings and notes against the selected asset, subcomponent, revision and viewing angle. The note file stays outside Git. Check with npm run feedback regularly as requested. After reading, use npm run feedback -- --read, then address specific issues and update the player. Preserve access to this panel when introducing the game.

## 2026-12-21, M0 resumed

The 19-slot checker passes on mark.glb (round first draft). Local feedback reviewed. Rework the helmet as squared-off interlocking plates, fitted to the actual founder, narrow optical apertures and a smoother restrained, brushed metal shell. Reduce clutter on the suit. Eliminate coplanar surfaces on the deck. Replace the coupe with the owner's white 2026 Roadster from the separate vehicle studio as specifically requested. Do not fetch any earlier superhero work. Use the same live URL and check npm run feedback throughout development. If needed, start the local Vite server via python3 Niepotrzebne/tools/open-local.py from project root.

Current authoring paths are art/mark, art/hangar, art/founder and art/gantry. Original round GLB at Niepotrzebne/m0/round.glb. Founder B is in development. The game loop is next. Use Blender CLI under /Applications/Blender.app/Contents/MacOS/Blender. Serialize short local previews using a shared temporary Niepotrzebne/render.lock directory and limit threads when the Mac is busy. Keep the remote first-flight branch, never change the published master branch. No public game deployment.

## 2026-12-21, 06:15 UTC

The angular brushed GI01, two-layer equipment library, founder B and animated head inside the visor have been exported and pushed to first-flight. All five GLBs pass the validator. A and B have been photographed under the same lens. Independent reviews of the stage, head and armor are in Niepotrzebne/reviews. The production record will move to M1 as soon as the revised stills are verified. No new player notes since the first five. The workshop service alcove, shifted stair, diffuser panels and tool cart are under test. Two writers own art/mark and art/founder exclusively during the revision. Only the integrator commits. The private comparison script is scripts/proof.mjs and the integration camera is art/photography.py. Source files and previews live in art/ and Niepotrzebne/m0 respectively.

## M0 complete · M1 first flight in progress

All three independent reviewers passed the revised M0 studies. The camera comparison and pilot close-up were shared with the player. Final private previews are Niepotrzebne/m0/m0.jpg, stage4.png, titanium.png and pilot.png. No reference images in Git. Helmet sweep passed 23 angles with three jaw positions. The deck had zero front surface depth ties in 42,660 probes from three positions, including the reported angle. Keep the final studio and flight cameras under review for visor highlights, natural eye tracking, assembly contact and aliasing. M0 project record synced.

M1 work lives in src/game. The profile format validates all five paired or central sockets, an optional second layer, four colours, surface, wear and assembly type. It keeps an editable draft and independent numbered snapshots. The rig shares the same paint and transforms in all modes. The first design tests exercise all 16,807 legal socket combinations. Next, connect the playable scene, shot timeline and flight model to the main entry. Keep the rotating standalone models accessible in lab.html. All player ratings stay private and local.
