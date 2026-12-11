# Home Interior Designer

An editable browser-based 3D floor-plan prototype plus a Blender scene generator for the drawing room and dining room.

## Blender version (higher-detail 3D scene)

1. Install and open Blender (https://www.blender.org/download/).
2. Open the repository folder or download `blender/create_interior.py`.
3. In Blender, switch to the **Scripting** workspace.
4. Click **Open**, select `create_interior.py`, then click **Run Script**.
5. The script builds both rooms with editable architectural elements, wall panelling, windows, furniture, materials, lights and a camera.
6. It saves `home_interior.blend` in the same folder as the script (or your home directory if the script is run without a saved .blend location).
7. Open the saved `.blend` file to continue editing. Press **F12** to render the overview.

The Blender model is a concept blockout based on the supplied photos. Room dimensions, window positions and furniture placement are placeholders, not measurements.

### Edit dimensions

At the top of `blender/create_interior.py`, edit:
- `DRAWING`: drawing room origin, width and depth.
- `DINING`: dining room origin, width and depth.
- `WALL_H`: wall height.

Run the script again to regenerate the scene. For accurate renovation planning, replace these placeholders with measured room dimensions and door/window positions first.

## Browser prototype

Open `index.html` in a modern browser with an internet connection. Three.js and OrbitControls are loaded from jsDelivr.

Features:
- Switch between drawing room and dining room.
- Edit room width, length and wall height (metres).
- Add sofas, armchairs, dining tables, dining chairs, coffee tables and consoles.
- Select and drag furniture across the floor.
- Rotate or delete selected furniture.
- Save the project in browser local storage.
- Export room layouts as JSON.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` publishes the static browser prototype when changes are pushed to `main`. In repository Settings → Pages, select **GitHub Actions** as the build and deployment source if required.
