from heapq import heappush, heappop
from os import environ, listdir


def main():
    indir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = ""
    for entry in listdir(indir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(indir + "/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    n, m, q = nums[0], nums[1], nums[2]
    answers = [0] * q
    qbase = 3 + 3 * m
    if m == 0:
        for i in range(q):
            j = qbase + 2 * i
            answers[i] = 0 if nums[j] == nums[j + 1] else -1
    else:
        # Group query indices by source, then by distinct target, so each
        # source is searched once and repeated pairs cost nothing extra.
        groups = {}
        for i in range(q):
            j = qbase + 2 * i
            s = nums[j]
            t = nums[j + 1]
            if s == t:
                answers[i] = 0
                continue
            targets = groups.get(s)
            if targets is None:
                groups[s] = {t: [i]}
            else:
                lst = targets.get(t)
                if lst is None:
                    targets[t] = [i]
                else:
                    lst.append(i)
        if groups:
            # Search from whichever side has fewer distinct origins: if the
            # distinct targets are fewer than the distinct sources, regroup
            # by target and run Dijkstra on the reversed graph, where the
            # distance from t back to s equals the original s-to-t distance.
            # The answer lists move with their pair, so output order and
            # repeated-pair handling are unchanged.
            if len(set().union(*groups.values())) < len(groups):
                regrouped = {}
                for s, targets in groups.items():
                    for t, lst in targets.items():
                        sources = regrouped.get(t)
                        if sources is None:
                            regrouped[t] = {s: lst}
                        else:
                            sources[s] = lst
                groups = regrouped
                adj = [[] for _ in range(n)]
                for j in range(3, qbase, 3):
                    adj[nums[j + 1]].append((nums[j], nums[j + 2]))
            else:
                adj = [[] for _ in range(n)]
                for j in range(3, qbase, 3):
                    adj[nums[j]].append((nums[j + 1], nums[j + 2]))
            dist = [0] * n
            stamp = [0] * n
            tstamp = [0] * n
            token = 0
            push = heappush
            pop = heappop
            for s, targets in groups.items():
                token += 1
                for t in targets:
                    tstamp[t] = token
                remaining = len(targets)
                stamp[s] = token
                dist[s] = 0
                heap = [(0, s)]
                while heap:
                    d, u = pop(heap)
                    if d != dist[u]:
                        continue
                    if tstamp[u] == token:
                        remaining -= 1
                        if remaining == 0:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        # Improvement test first: it short-circuits the stamp
                        # check on the common improving relaxation, and an
                        # unstamped v is still caught by the stamp test.
                        if nd < dist[v] or stamp[v] != token:
                            stamp[v] = token
                            dist[v] = nd
                            push(heap, (nd, v))
                for t, lst in targets.items():
                    a = dist[t] if stamp[t] == token else -1
                    for i in lst:
                        answers[i] = a
    with open(outdir + "/" + name[:-2] + "out", "wb") as f:
        f.write(("\n".join(map(str, answers)) + "\n").encode())


main()
