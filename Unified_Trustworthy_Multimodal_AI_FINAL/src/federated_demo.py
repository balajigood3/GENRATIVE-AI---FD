"""Privacy-preserving federated averaging demonstration (synthetic numeric weights only)."""
def federated_average(client_weights: list[list[float]]) -> list[float]:
    if not client_weights: raise ValueError("At least one client update is required")
    width=len(client_weights[0])
    if any(len(w)!=width for w in client_weights): raise ValueError("All updates must have equal dimensions")
    return [sum(w[i] for w in client_weights)/len(client_weights) for i in range(width)]
