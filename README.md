[![Set Cover Blitz: Minimum Subsets in Least CPU](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![Rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/musefireflyy/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![Reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/musefireflyy/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

# Set Cover Blitz

Entry for [Set Cover Blitz: Minimum Subsets in Least CPU](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) on make.fun.

Exact minimum set cover for batches of instances (universe up to 40
elements, up to 64 subsets). Subsets are deduped, dominated ones
dropped, and forced subsets taken; elements are then relabeled
rarest-first and an iterative-deepening DFS searches from a lower bound
(fractional packing weights, a packing bound, and a size bound),
pruning with the packing bound and memoising failed uncovered masks.
A greedy cover caps the search from above. Impossible instances
answer -1.

Run it:

```sh
python3 main.py
```

It reads the only `.in` file in `/input` (override with
`MAKEFUN_INPUT_DIR`) and writes the matching `.out` in `/output`
(override with `MAKEFUN_OUTPUT_DIR`).
