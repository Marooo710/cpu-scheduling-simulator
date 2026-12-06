import unittest
from scheduler import Process, ALGORITHMS, simulate, compare_all


class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.procs = [Process("P1", 0, 5, 3), Process("P2", 1, 2, 1), Process("P3", 2, 1, 2)]

    def by_pid(self, result):
        return {x["Process"]: x for x in result["rows"]}

    def test_fcfs(self):
        out = simulate(self.procs, ALGORITHMS[0])
        self.assertEqual([(x["pid"], x["start"], x["end"]) for x in out["timeline"]],
                         [("P1", 0, 5), ("P2", 5, 7), ("P3", 7, 8)])
        self.assertEqual(self.by_pid(out)["P2"]["Waiting"], 4)

    def test_sjf_non_preemptive(self):
        out = simulate(self.procs, ALGORITHMS[1])
        self.assertEqual([x["pid"] for x in out["timeline"]], ["P1", "P3", "P2"])

    def test_srtf_preemption(self):
        out = simulate(self.procs, ALGORITHMS[2])
        self.assertEqual([x["pid"] for x in out["timeline"]], ["P1", "P2", "P3", "P1"])
        self.assertEqual(self.by_pid(out)["P1"]["Completion"], 8)
        self.assertEqual(self.by_pid(out)["P1"]["Response"], 0)

    def test_priority_nonpreemptive(self):
        out = simulate(self.procs, ALGORITHMS[3])
        self.assertEqual([x["pid"] for x in out["timeline"]], ["P1", "P2", "P3"])

    def test_priority_preemptive(self):
        out = simulate(self.procs, ALGORITHMS[4])
        self.assertEqual([x["pid"] for x in out["timeline"]], ["P1", "P2", "P3", "P1"])

    def test_round_robin_arrival_and_queue(self):
        out = simulate(self.procs, ALGORITHMS[5], quantum=2)
        self.assertEqual([x["pid"] for x in out["timeline"]], ["P1", "P2", "P3", "P1"])
        self.assertEqual(self.by_pid(out)["P2"]["Response"], 1)

    def test_idle_time(self):
        out = simulate([Process("P1", 3, 2), Process("P2", 7, 1)], ALGORITHMS[0])
        self.assertEqual(out["timeline"][0], {"pid": "IDLE", "start": 0, "end": 3})
        self.assertEqual(out["stats"]["CPU Utilization"], 37.5)

    def test_simultaneous_arrival_stable_order(self):
        procs = [Process("P2", 0, 2), Process("P1", 0, 2)]
        out = simulate(procs, ALGORITHMS[0])
        self.assertEqual([x["pid"] for x in out["timeline"]], ["P2", "P1"])

    def test_invariants_every_algorithm(self):
        for out in compare_all(self.procs, quantum=2):
            self.assertEqual(out["stats"]["Total Time"], 8)
            self.assertEqual(sum(x["end"] - x["start"] for x in out["timeline"] if x["pid"] != "IDLE"), 8)
            for row in out["rows"]:
                self.assertEqual(row["Turnaround"], row["Completion"] - row["Arrival"])
                self.assertEqual(row["Waiting"], row["Turnaround"] - row["Burst"])
                self.assertGreaterEqual(row["Response"], 0)

    def test_reject_invalid_input(self):
        for bad in ([], [Process("P1", 0, 0)], [Process("P1", -1, 1)],
                    [Process("P1", 0, 1), Process("P1", 1, 2)]):
            with self.assertRaises(ValueError):
                simulate(bad, ALGORITHMS[0])
        with self.assertRaises(ValueError):
            simulate(self.procs, ALGORITHMS[5], 0)


if __name__ == "__main__":
    unittest.main()
