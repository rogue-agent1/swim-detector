#!/usr/bin/env python3
"""SWIM — scalable weakly-consistent infection-style membership."""
import random, sys, time

class Member:
    def __init__(self, mid):
        self.id = mid
        self.alive = True
        self.incarnation = 0
        self.suspected = set()
        self.members = set()
    def ping(self, target):
        return target.alive and random.random() > 0.05
    def indirect_ping(self, target, helpers):
        for h in random.sample(list(helpers), min(3, len(helpers))):
            if h.alive and h.ping(target):
                return True
        return False

def simulate(n=10, rounds=15, fail_at=5):
    members = [Member(i) for i in range(n)]
    for m in members:
        m.members = {x.id for x in members}
    print(f"SWIM: {n} members, failing node 0 at round {fail_at}\n")
    for r in range(rounds):
        if r == fail_at:
            members[0].alive = False
            print(f"Round {r}: *** Node 0 CRASHED ***")
        prober = members[random.randint(1, n-1)]
        if not prober.alive: continue
        target = members[random.randint(0, n-1)]
        if target.id == prober.id: continue
        if prober.ping(target):
            prober.suspected.discard(target.id)
        else:
            helpers = [m for m in members if m.id not in (prober.id, target.id) and m.alive]
            if prober.indirect_ping(target, helpers):
                prober.suspected.discard(target.id)
            else:
                prober.suspected.add(target.id)
                print(f"Round {r}: Node {prober.id} suspects node {target.id}")
    print(f"\nFinal suspicions:")
    for m in members:
        if m.alive and m.suspected:
            print(f"  Node {m.id} suspects: {m.suspected}")

if __name__ == "__main__":
    simulate(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
