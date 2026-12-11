# Home Interior Designer

An editable browser-based 3D floor-plan prototype plus a Blender scene generator for the drawing room and dining room.

## Blender version

1. Install Blender: https://www.blender.org/download/
2. Open the repository folder or download `blender/create_interior.py`.
3. In Blender, switch to the **Scripting** workspace.
4. Open `create_interior.py` and click **Run Script**.
5. The script builds the rooms and saves `home_interior.blend` plus three preview renders in the current working directory.

Open the saved `.blend` file to edit the scene. Press **F12** to render the active camera. The model's room dimensions and placements are visual estimates, not measured survey data.

### Configure dimensions

Edit the `DRAW`, `DIN`, and `H` values near the top of `blender/create_interior.py` before regenerating. Replace these placeholders with measured room dimensions and door/window positions for renovation-grade accuracy.

## Blender quality-control pipeline

Every Blender build now has separate technical and visual gates:

1. **Technical validation:** GitHub Actions generates the scene, verifies the saved `.blend` exists, reopens it in Blender, checks expected editable objects/materials/cameras, and renders all three cameras at test resolution. Invalid or missing outputs fail the workflow.
2. **Visual inspection:** the workflow uploads a `home-interior-candidate` artifact after technical tests pass. The renders must be opened and compared against the original reference photographs. This is a manual visual judgement; passing technical tests does not mean the model looks accurate.
3. **Acceptance:** the workflow does not publish an accepted artifact by default. Only after visual inspection passes should a workflow be manually dispatched with `visual_review_passed=true`. That produces a separate `home-interior-accepted` artifact. If visual inspection fails, revise the Blender scene and rebuild; do not approve it.

The technical validator is `blender/validate_scene.py`. It checks file/scene integrity and renderability, not aesthetic similarity or photographic fidelity.

## Browser prototype

Open `index.html` in a modern browser with an internet connection. Three.js and OrbitControls are loaded from jsDelivr.

Features:
- Switch between drawing room and dining room.
- Edit room width, length and wall height.
- Add and move furniture.
- Rotate or delete selected furniture.
- Save the project in browser local storage.
- Export room layouts as JSON.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` publishes the static browser prototype when changes are pushed to `main`. In repository Settings → Pages, select **GitHub Actions** as the build and deployment source if required.
