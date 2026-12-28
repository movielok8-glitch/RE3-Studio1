# Stage 2 — Google Colab Cloud Render Setup

## Goal
Run the existing RE3 Studio Blender benchmark from an Android phone using a temporary Google Colab runtime. This stage tests cloud execution only; it is not the finished automated production system.

## Open the notebook
1. Open this notebook in GitHub: `notebooks/RE3_Studio_Colab.ipynb`.
2. In Google Colab, choose **File → Open notebook → GitHub**.
3. Enter repository: `movielok8-glitch/RE3-Studio1`.
4. Select `notebooks/RE3_Studio_Colab.ipynb`.
5. Run the cells from top to bottom and allow the package installation to finish.

## Expected result
- Blender version is printed.
- Repository is cloned into the temporary Colab runtime.
- Blender runs `blender/scene_builder.py` in background mode.
- The notebook reports the number of generated PNG frames.
- A ZIP archive of the frames is offered for download.

The current benchmark is configured for 120 frames (5 seconds at 24 fps), despite the initial planning target of a 10-second benchmark. Treat this as a short smoke test, not a duration acceptance test.

## Troubleshooting
- **Runtime disconnected / out of memory:** reconnect and rerun from the first cell. Free runtimes can be reclaimed at any time.
- **Package install fails:** restart the runtime and rerun the install cell. Availability of system packages can change.
- **No PNG frames:** inspect the Blender stdout/stderr printed by the render cell. Do not mark the stage successful unless frames are actually present.
- **Download fails:** rerun the packaging cell while the runtime is still active.

## Limits and safety
- Colab free compute is temporary, quota-limited, and not guaranteed.
- Do not treat Colab as persistent storage or a 24/7 server.
- Keep source code and project files in GitHub; save rendered outputs separately.
- This notebook does not connect paid AI APIs or third-party accounts.
- The notebook does not upload anything to GitHub or Google Drive automatically.
