import argparse
from pathlib import Path
import sys
from time import perf_counter


REPO = Path(__file__).resolve().parent
INPUT_MESH = r"E:\projects\Lattice\cube_8_nodes.stl"
OUTPUT_MESH = REPO / "out" / "cube-lite-16.obj"
SDF_GRID_N = 17  # Sample points per axis. Each axis has SDF_GRID_N - 1 cells.
MIN_CUT_GRID_SCALE = None  # None uses the SDF grid size, as in the original demo.


def main():
    parser = argparse.ArgumentParser(description="Reconstruct a mesh using the pretrained PoNQ CNN.")
    parser.add_argument("--repo", type=Path, default=REPO)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path, default=OUTPUT_MESH)
    parser.add_argument("--grid-n", type=int, default=SDF_GRID_N)
    parser.add_argument("--grid-scale", type=float, default=MIN_CUT_GRID_SCALE)
    parser.add_argument("--lite", action="store_true", help="Use one representative point per active voxel.")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    args = parser.parse_args()
    if args.grid_n < 2:
        parser.error("--grid-n must be at least 2")
    if args.grid_scale is not None and not 0 < args.grid_scale < float("inf"):
        parser.error("--grid-scale must be finite and positive")

    import igl
    import numpy as np
    import torch

    sys.path.insert(0, str(args.repo.resolve() / "src" / "utils"))

    import mesh_tools
    from ABC_dataset import make_mask_close
    from CNN_to_PoNQ_or_lite import CNN_to_PoNQ
    from SDF_CNN import CNN_3d_multiple_split

    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("PyTorch could not access CUDA. Select --device cpu.")
    print(f"PyTorch {torch.__version__} | device: {device}")
    grid_n = args.grid_n
    start = perf_counter()
    model = CNN_3d_multiple_split(device=device)
    weights = args.repo / "data" / "pretrained_PoNQ_ABC.pt"
    model.load_state_dict(torch.load(str(weights), map_location=device))
    model.to(device).eval()

    input_mesh = args.input or (INPUT_MESH if args.repo == REPO else args.repo / "data" / "bunny.obj")
    vertices, faces = igl.read_triangle_mesh(str(input_mesh))
    if not len(vertices) or not len(faces):
        raise RuntimeError(f"Could not read triangles from {input_mesh}")
    vertices = 2 * mesh_tools.NDCnormalize(vertices)
    points = mesh_tools.mesh_grid(grid_n, True)
    sdf = igl.signed_distance(points, vertices, faces)[0].reshape((grid_n,) * 3)
    sdf_tensor = torch.as_tensor(sdf, dtype=torch.float32, device=device)[None, None]
    mask = torch.as_tensor(make_mask_close(sdf, grid_n), dtype=torch.bool, device=device).reshape(1, -1)
    with torch.no_grad():
        ponq = CNN_to_PoNQ(model, sdf_tensor, grid_n, mask, subd=int(args.lite), device=device)
        grid_scale = args.grid_scale
        if grid_scale is None:
            grid_scale = (grid_n - 1) / 2 if args.lite else grid_n
        vertices, faces = ponq.min_cut_surface(grid_scale, add_noise=args.lite)

    if not len(vertices) or not len(faces) or not np.isfinite(vertices).all():
        raise RuntimeError("PoNQ returned an empty or non-finite mesh.")
    if args.output.suffix.lower() != ".obj":
        parser.error("--output must end in .obj")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    mesh_tools.export_obj(vertices, faces, str(args.output.with_suffix("")))
    print(f"{args.output.resolve()} | {len(vertices)} vertices, {len(faces)} triangles | {perf_counter() - start:.2f} s")


if __name__ == "__main__":
    main()
