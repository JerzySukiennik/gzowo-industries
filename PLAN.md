# Gzowo Industries

## Target

Build a new, playable, single-player coastal flight game. A player should recognize their own design in the launch, in reflections during flight, and behind the glass on the way home. Priority is cinematic quality at a playable frame rate on the 2019 MacBook Pro. Never use code or assets from earlier games. All production art, characters and staging must be original or licensed for distribution. Keep the local film library out of Git and out of the web build.

## Direction

The first Mark now has an angular, articulated face shield with twin optical apertures, restrained champagne alloy, broad brushed titanium panels and a vertical twin-channel cell. Cherry paint is available at the design bench. Curved glazed concrete and slatted wood around a recessed machine floor. Sunset afterglow over a dark Pacific, warm service lights, cool task lighting and reflected strips of both in the clearcoat. Thin ivory instrumentation, amber for action, ice blue for system feedback. Polish player-facing text. A capable, recognizable fictional founder, a distinctive gaze and expressions that anticipate the machinery.

## Milestones and acceptance

1. **M0 / Look development.** Read the complete brief and notes. Sample the ten designated videos. Freeze the part contract and write a validator. Model the service bay, shell and founder in parallel in Blender. Assemble a real lit Blender frame, compare two portrait routes under the same lens, check against the local reference frames. Fresh independent critics for armor, space and face. Iterate on their findings. Show the frame and the head study even as work continues.
2. **M1 / First flight.** Implement the asset loader and test harness, workbench orbit, layered fitting and finish choices, save, mechanical assembly with a reactive close-up and skip, animated door, controllable flight, braking and landing over the Pacific, and a reliable way back. Verify the actual game with visible-window screenshots, fixed-step playback, performance telemetry and new assembly and flight critics. Publish a local link after the slice is playable.
3. **M2 / Home.** Connect the cliff exterior, observation lounge, piano, stairs, living quarters and the glass Armory. Let the pilot visit the collection and recall a stored Mark. Inspect scale, light transitions and corridor clearances.
4. **M3 / Variants.** More parts, hardpoint placement, finishes, wear and depth-two attachments. Associate suitcase, self-propelled and flowing assembly paths with stored designs. Test all paths at full length and when skipped.
5. **M4 / Test range.** Add original flight and rescue objectives, hostile machines, defensive fire, hit feedback, consequences and recovery. Play each objective to completion. Check HUD legibility and difficulty.
6. **M5 / Release candidate.** Polish opening, sound, options, controls, persistence, scalable rendering and accessibility. Replay a clean profile through the loop. Compare final motion with selected clips and report measured limits. Deployment is a separate, explicit user action.

## Build and review

- Model in meters with Blender 4.5, export glTF, load in Three.js WebGL2. Use fixed-step flight, time-based secondary motion, cinematic cuts driven by the same scene state and a spring camera. See DECISIONS.md for changes from the proposal.
- Each builder owns one directory and its named export. The integrator owns the contract, runtime, integration shots, tests and Git. Reviewers inspect the working shots and the corresponding reference side by side, write separate reports, and return findings to the builder.
- For each handoff, check node names, pivots, scale, materials, contacts, transitions, shot boundaries and runtime cost. Use rendered evidence at normal size. Record unresolved defects explicitly. Target 60 fps in flight, 45 under load, 30 for close-ups. Collect GPU timing when the device exposes it.
- Ordinary single-frame previews may run locally. Send long bakes or movie renders to a suitable remote GPU. Use only the approved HP tool on the secondary computer.
- Keep PROGRESS.md current. At milestones, save previews locally, share them, update the project record and continue. Scan every staged change before committing. Push only the isolated first-flight branch. Preserve existing Pages settings and all other branches.
