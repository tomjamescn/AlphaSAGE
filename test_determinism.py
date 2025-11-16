"""
Test script to verify determinism of torch.linalg.lstsq
This demonstrates the non-deterministic behavior even on the same hardware
"""
import torch
import numpy as np

def test_lstsq_determinism(seed=42, n_runs=5):
    """Test if lstsq produces identical results across multiple runs"""

    # Create test data
    torch.manual_seed(seed)
    np.random.seed(seed)

    n_samples, n_features = 1000, 50
    x = torch.randn(n_samples, n_features, device='cuda')
    y = torch.randn(n_samples, 1, device='cuda')

    results = []

    print("Testing torch.linalg.lstsq determinism...")
    print(f"Input shape: x={x.shape}, y={y.shape}")
    print(f"Seed: {seed}\n")

    for i in range(n_runs):
        # Reset seed before each run
        torch.manual_seed(seed)
        torch.cuda.manual_seed(seed)

        # Perform lstsq
        coef = torch.linalg.lstsq(x, y).solution
        results.append(coef.cpu().numpy())

        print(f"Run {i+1}: First 3 coefficients = {coef[:3, 0].cpu().numpy()}")

    # Check if all results are identical
    print("\n" + "="*60)
    all_identical = True
    for i in range(1, n_runs):
        max_diff = np.abs(results[i] - results[0]).max()
        if max_diff > 1e-7:
            all_identical = False
            print(f"Run {i+1} vs Run 1: Max difference = {max_diff:.2e} ❌")
        else:
            print(f"Run {i+1} vs Run 1: Max difference = {max_diff:.2e} ✓")

    print("="*60)
    if all_identical:
        print("✅ Results are DETERMINISTIC (all runs identical)")
    else:
        print("❌ Results are NON-DETERMINISTIC (runs differ)")

    return all_identical

def test_with_deterministic_mode(seed=42, n_runs=5):
    """Test with deterministic algorithms enabled"""

    print("\n" + "#"*60)
    print("# Testing WITH torch.use_deterministic_algorithms(True)")
    print("#"*60 + "\n")

    # Enable deterministic mode
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

    return test_lstsq_determinism(seed, n_runs)

def test_without_deterministic_mode(seed=42, n_runs=5):
    """Test without deterministic algorithms (original code behavior)"""

    print("\n" + "#"*60)
    print("# Testing WITHOUT deterministic mode (ORIGINAL CODE)")
    print("#"*60 + "\n")

    # Disable deterministic mode (like original code)
    torch.use_deterministic_algorithms(False)
    torch.backends.cudnn.deterministic = False
    torch.backends.cudnn.benchmark = True

    return test_lstsq_determinism(seed, n_runs)

if __name__ == '__main__':
    if not torch.cuda.is_available():
        print("CUDA not available. This test requires GPU.")
        exit(1)

    print("="*60)
    print("DETERMINISM TEST FOR torch.linalg.lstsq")
    print("Same hardware, same seed, multiple runs")
    print("="*60)

    # Test without deterministic mode first (original behavior)
    result1 = test_without_deterministic_mode(seed=42, n_runs=5)

    # Test with deterministic mode
    try:
        result2 = test_with_deterministic_mode(seed=42, n_runs=5)
    except Exception as e:
        print(f"\n⚠️ Deterministic mode failed with error: {e}")
        print("This is expected - some operations don't have deterministic implementations")
        result2 = False

    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"Original code (no deterministic mode): {'✅ Deterministic' if result1 else '❌ Non-deterministic'}")
    print(f"With deterministic mode enabled:       {'✅ Deterministic' if result2 else '❌ Non-deterministic (or not supported)'}")
    print("="*60)
