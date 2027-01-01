import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { parse } from "yaml";
import { LINES, STOPS, checkPaths, rows, stations } from "../src/lib/map.ts";

const { paths } = parse(readFileSync(new URL("../../data/resources.yml", import.meta.url), "utf8"));

test("the real paths fit the map", () => {
  assert.deepEqual(checkPaths(paths), []);
  assert.equal(stations(paths).length, Object.keys(STOPS).length);
});

test("a stop or path the map does not know is reported", () => {
  const broken = structuredClone(paths);
  broken[0].steps[0].stop = "moon";
  broken[1].id = "new-path";
  const found = checkPaths(broken).join("\n");
  assert.match(found, /moon/);
  assert.match(found, /new-path/);
});

test("steps that run backwards on the map are reported", () => {
  const broken = structuredClone(paths);
  broken[0].steps.reverse();
  assert.match(checkPaths(broken).join("\n"), /order/);
});

test("the vertical map lists every stop once and ends each line at its last stop", () => {
  const list = rows(paths);
  assert.deepEqual(list.map((row) => row.stop), Object.keys(STOPS));
  for (const path of paths) {
    const line = LINES[path.id as keyof typeof LINES];
    const last = list.find((row) => row.stop === path.steps.at(-1).stop)!;
    assert.equal(last.tracks.find((track) => track.line === line)?.to, "middle");
  }
});
