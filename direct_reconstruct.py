from pathlib import Path
import sys
from time import perf_counter

import torch

REPO = Path(__file__).resolve().parent
INPUT_MESH = REPO / "data" / "bunny.obj"
OUTPUT_MESH = REPO / "out" / "bunny-direct.obj"
GRID_N = 32
SURFACE_SAMPLES = 100_000
EPOCHS = 400
LEARNING_RATE = 0.001
SAMPLE_FRACTION = 0.1
DEVICE = "auto"  # auto, cpu, or cuda


def main():
    sys.path.insert(0, str(REPO / "src" / "utils"))
    import mesh_tools
    from direct import initialize_model, train_simple
    from tqdm import trange

    device = DEVICE
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("PyTorch could not access CUDA. Set DEVICE to cpu.")
    print(f"PyTorch {torch.__version__} | device: {device}")
    start = perf_counter()
    samples, normals = mesh_tools.load_shape(str(INPUT_MESH), "NDC", SURFACE_SAMPLES)
    if len(samples) == 0:
        raise ValueError(f"No surface samples from {INPUT_MESH}")
    model = initialize_model(None, device, samples, GRID_N)
    optimizer = torch.optim.Adam([model.points], lr=LEARNING_RATE)
    surface = torch.as_tensor(samples, dtype=torch.float32, device=device)
    surface_normals = torch.as_tensor(normals, dtype=torch.float32, device=device)
    print(f"{len(samples)} surface samples, {len(model.points)} initial PoNQ points")
    for _ in trange(EPOCHS, desc="Direct optimization"):
        train_simple(model, optimizer, surface, sample_fac=SAMPLE_FRACTION)

    with torch.no_grad():
        model.cluster_samples_quadrics_normals(surface, surface_normals)
        vertices, faces = model.min_cut_surface(GRID_N)
    if not len(vertices) or not len(faces):
        raise RuntimeError("Direct optimization returned an empty mesh.")
    OUTPUT_MESH.parent.mkdir(parents=True, exist_ok=True)
    mesh_tools.export_obj(vertices, faces, str(OUTPUT_MESH.with_suffix("")))
    print(f"{OUTPUT_MESH} | {len(vertices)} vertices, {len(faces)} triangles | {perf_counter() - start:.2f} s")


if __name__ == "__main__":
    main()
