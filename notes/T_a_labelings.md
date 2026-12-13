# Two labelings of T(a) for every a ≥ 2

Use the tree from [first-look](first-look.md). Its core has paths A-x-B and x-r-c-s. Attach a leaves to A and four to B. There are a+10 vertices and a+9 edges.

Start with T(2).

| Labeling | A | x | B | r | c | s | A leaves | B leaves |
|---|---|---|---|---|---|---|---|---|
| Odd graceful | 0 | 1 | 4 | 16 | 3 | 20 | 19, 21 | 9, 11, 13, 15 |
| Super edge-magic | 3 | 4 | 2 | 1 | 9 | 5 | 8, 12 | 6, 7, 10, 11 |

In the first row the core differences are 1, 3, 15, 13, 17. The leaves supply 19, 21 and 5, 7, 9, 11. All vertex labels are distinct in 0 through 21. For each leaf number j from 3 through a at A, assign 2j+17. Since A has label 0, each new difference is the next odd number, ending at 2a+17.

In the second row the core sums are 7, 6, 5, 10, 14. The leaves supply 11, 15 and 8, 9, 12, 13. The vertices use 1 through 12 once each. For each leaf number j from 3 through a at A, assign j+10. Since A has label 3, each new sum is the next integer, giving 5 through a+13. Assign an edge with sum S the label 2a+24−S. This uses a+11 through 2a+19 once each and makes every total 2a+24.

Thus both labelings exist throughout the range where the earlier alpha-deficit result rules out alpha-labelings. No novelty claim is made.
