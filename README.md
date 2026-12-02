# Lab 10 and Project 02 "Ignite StarterKit"

Procedural "Ignite" effect made with Geometry Nodes in Blender.
(Replace this line with a sentence about *your* effect. The examiner has
to should not have to read "procedural ignite effect" more times than they had hot dinners.)

## Requirements
- Blender
- ffmpeg
- make
- imagination

# Concept (Project 02 Phase 1)

- Route: A (rework Project 01) / B (new video)
- Ignite concept (one paragraph):
- Storyboard: add 4 to 6 panels (images or photos of sketches) to this folder

## Practical 10 steps
Each script clears the scene before it builds, so run it in a new file, not in your Project 01 file, unless you fancy starting Project 01 again.

| Script | What it teaches |
|---|---|
| scripts/steps/step_01_transform.py | First node tree; keyframing node inputs |
| scripts/steps/step_02_group_inputs.py | Group inputs on the modifier; set_input() |
| scripts/steps/step_03_scene_time_loop.py | Scene Time; a seamless loop with no keyframes |
| scripts/steps/step_04_instance_on_points.py | Instance on Points; Join Geometry; Switch |
| scripts/steps/step_05_distribute_random.py | Distribute Points on Faces; Random Value fields |
| scripts/ignite_starter.py | Step 6: the Ignite effect for Project 02 |

## Build and render
```
make            # the whole lot: clean, scene, full size frames, all four videos (make a cup of tea!)
make scene      # build blend/ignite.blend from scripts/ignite_starter.py
make preview    # render the frames at 25% size (quick look)
make frames     # render the frames at 1920x1080 (slow bit, several cups of tea)
make videos     # MP4, MOV, AVI and MXF in video/
make clean      # delete frames and videos
```
Try a short preview first: `make preview END_FRAME=48`

## Geometry Nodes inputs
| Input | What it controls |
|---|---|
| Progress | 0 = not a spark, 1 = full blaze |
| Density | Number of spikes |
| Flame Height | Length of the spikes |
| Flicker | Amount of looping noise |
| Seed | Random layout |
| Loop Frames | Length of the loop (240 = 10 s at 24 fps) |

Add your own inputs to this table as you customise effect.

## Submitting
GitHub turns away any file over 100 MB, so the MOV and MXF stay out of the repo. Commit MP4 and put OneDrive links to the others make sure they are not open links (keep them private the same are your repo).
