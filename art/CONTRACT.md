# GI mechanical interface v1

## Shared space

Blender uses meters, +Z up, facing -Y. Standard Y-up GLB maps (x,y,z) to (x,z,-y). In game +Y is up and +Z is forward. Left (L) is the wearer's left, +X in both spaces. No root scale or rotation in game. Author all origins on their real joints, unscaled. Use ASCII letters, numbers and underscores in node and material names. No automatic suffixes. Node names are unique within each export.

The soles and the TOP of the platform are at world zero. Hip center 1.00 m, shoulder pivots at ±0.232 m and 1.51 m high, elbows at ±0.304 m and 1.205 m high, wrists at ±0.338 m and 0.94 m high. Arms rest just clear of the body. Stance 0.33 m between ankle centers. Eye midpoint at Blender (0,-0.085,1.746), jaw bottom 1.615 m, crown 1.865 m, shell top about 1.90 m. Head pivot at (0,0,1.645). Inner face room must accommodate ±0.094 m width, nose at -0.126 m. Hair can hide under the helmet.

## Suit library

File public/models/mark.glb. One root GI01. Nested empties named joint_<slot>, pivot at the relevant anatomical joint. Hierarchy:

    GI01
      joint_pelvis
        joint_abdomen
          joint_chest
            joint_back
            joint_head
            joint_shoulder_L / R
              joint_upperarm_L / R
                joint_forearm_L / R
                  joint_hand_L / R
        joint_thigh_L / R
          joint_shin_L / R
            joint_foot_L / R

The paired notation expands to separate names ending in _L and _R. The shoulder and upperarm pivots can coincide. All joint axes aligned with world in rest. Per joint, parent all plates to one identity-transform empty shell_<slot>. Underlayers and body stay OUTSIDE that empty under their joint. Each plate moves rigidly. Parent moving glass and front helmet shell to visor under shell_head, pivot on temple with negative local X rotation opening upwards in Blender. Upper rear airbrakes pivot as flap_L and flap_R. Front visor covers the face when closed. No human head in this file. Keep the articulated dark pressure suit substantial enough to be seen before assembly, including neck, gloves, fingers, knees and boots.

Use named empties on the actual emitting surfaces: cell, palm_L, palm_R, sole_L, sole_R, optic. Parent to their moving plate. Use fixed socket empties named hp_<slot> on the outer surface for chest, back, shoulder pair, forearm pair and shin pair. No meshless socket may be stripped. Keep shell meshes joined by material where possible. Main material zones are GI_Paint, GI_Alloy, GI_Trim, GI_Glow, GI_Glass, GI_Suit. Extra technical materials allowed. Use emissive strength extension where needed. No bundled lights, cameras or background. Art source under art/mark.

## Founder

File public/models/founder.glb. Root Founder at Blender world zero. Geometry in meter coordinates matching the above head, including a short neck which disappears inside the seal. The game reparents the root to joint_head with rest pose preserved. Use Hair, Eye_L, Eye_R for movable hair and eyeball groups, use ARKit names for morph targets (eyeBlinkLeft, browInnerUp, jawOpen, mouthSmileLeft etc.). L is anatomical left. Separate wet eyes, sculpted lids and mouth. No flat image animation. No background, lights, cameras, actor scan or likeness. Art source under art/founder.

## Workshop

File public/models/hangar.glb. Root Hangar at zero. Pad center at (0,0,0). Exit centered on -Y in Blender about 10 m away, clear width 8 m minimum and height 4 m minimum, one movable assembly Door sliding upwards. No obstacles in flight corridor, no external sky or sea. Service arm bases at (±1.45,+0.52,0), mounted on the floor, empty circles reserved for integrator. Keep a clean clear view from (0,-4,1.5) and (±2.2,-4,1.2) to center. Place a workbench at the side. Use named material Floor for main floor surface. No export of lighting/cameras. Art source under art/hangar.

## Runtime metadata

The versioned parts manifest defines each slot's parent, attachment path in game coordinates, time to seat, lock order, mass, exposed socket and allowed additions. Variants select geometry on these same anchors. The runtime validates stored designs, including attachment compatibility, before rendering or flight. Exterior components are children of their plate, so paint, animation, effects, damage and recall use the same definition. Test scripts reject missing or duplicate nodes, malformed coordinates, wrong parentage, lost pivots, incompatible equipment and unsupported manifest versions.
