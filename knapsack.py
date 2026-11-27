"""knapsack.py - 0/1 Knapsack (Dynamic Programming) for vehicle loading.

dp[i][w] = best total value using the first i parcels with capacity w
    dp[i][w] = dp[i-1][w]                                   if weight(i) > w
    dp[i][w] = max(dp[i-1][w], dp[i-1][w-weight(i)] + value(i))   otherwise

Time  : O(n * W)      Space : O(n * W)   (n parcels, W vehicle capacity)
"""
from sorting import load_parcels, merge_sort


def knapsack(parcels, capacity):
    """Return (dp_table, selected_parcels, total_value, total_weight)."""
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wt, val = parcels[i - 1]["weight"], parcels[i - 1]["value"]
        for w in range(capacity + 1):
            if wt <= w:
                dp[i][w] = max(dp[i - 1][w], val + dp[i - 1][w - wt])
            else:
                dp[i][w] = dp[i - 1][w]

    # Backtrack: if the value changed when parcel i was added, parcel i was taken.
    selected, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(parcels[i - 1])
            w -= parcels[i - 1]["weight"]
    selected.reverse()
    return dp, selected, dp[n][capacity], sum(p["weight"] for p in selected)


def print_dp_table(dp):
    print("\nDP TABLE (rows = parcels added so far, columns = capacity 0..W):\n")
    for row in dp:
        print(row)


if __name__ == "__main__":
    CAPACITY = 15
    parcels = merge_sort(load_parcels())          # sorted list, as in the pipeline
    dp, chosen, profit, weight = knapsack(parcels, CAPACITY)
    print_dp_table(dp)
    print("\nSelected Parcels:")
    for p in chosen:
        print(p["id"])
    print(f"\nTotal Weight = {weight} kg (capacity {CAPACITY} kg)")
    print("Total Profit =", profit)
