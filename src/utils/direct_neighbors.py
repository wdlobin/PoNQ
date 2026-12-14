from scipy.spatial import cKDTree
import torch


def nearest_indices(queries, reference, k=1):
    """Find exact neighbors on CPU and return their indices on the input device."""
    tree = cKDTree(reference.detach().cpu().numpy())
    _, indices = tree.query(queries.detach().cpu().numpy(), k=k)
    return torch.as_tensor(indices, dtype=torch.long, device=queries.device)


def chamfer_squared(samples, points):
    closest_points = nearest_indices(samples, points)
    closest_samples = nearest_indices(points, samples)
    return ((samples - points[closest_points]) ** 2).sum(-1).mean() + (
        (points - samples[closest_samples]) ** 2
    ).sum(-1).mean()
