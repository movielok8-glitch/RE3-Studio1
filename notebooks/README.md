# Stage 2 — Google Colab Cloud Render Setup

## Goal
Run the RE3 Studio Blender benchmark from an Android phone using a temporary Google Colab runtime. This tests cloud rendering, MP4 assembly, and basic technical validation. It is not yet the finished story-to-video automation system.

## Open the notebook
1. Open the notebook in Colab: https://colab.research.google.com/github/movielok8-glitch/RE3-Studio1/blob/main/notebooks/RE3_Studio_Colab.ipynb
2. Run the cells from top to bottom.
3. Wait for Blender installation and rendering to finish.
4. Download the generated ZIP while the runtime is active.

## Expected result
- Blender version is printed.
- Repository is cloned into the temporary Colab runtime.
- Blender renders exactly 240 PNG frames (10 seconds at 24 FPS).
- FFmpeg assembles the frames into `output/re3_benchmark.mp4`.
- The quality checker validates the frame count and confirms the MP4 is readable by ffprobe.
- A ZIP containing the PNG frames and MP4 is offered for download.

## Troubleshooting
- **Runtime disconnected / out of memory:** reconnect and rerun from the first cell. Free runtimes can be reclaimed at any time.
- **Package install fails:** restart the runtime and rerun the install cell. Package availability can change.
- **Blender render fails:** inspect the stdout/stderr printed by the render cell and share the final error lines.
- **Frame count is not 240:** do not mark the test as passed; share the reported count.
- **FFmpeg or ffprobe fails:** share the exact error output.

## Limits
- Colab free compute is temporary, quota-limited, and not guaranteed.
- Do not treat Colab as persistent storage or a 24/7 server.
- Keep source code in GitHub and save rendered output separately.
- The notebook does not upload output to GitHub or Drive automatically.
- This benchmark does not yet include character rigging, automatic story generation, or AI text-to-3D.
