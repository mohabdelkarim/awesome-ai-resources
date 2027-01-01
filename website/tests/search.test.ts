import assert from "node:assert/strict";
import { test } from "node:test";
import { emptyState, fromQuery, isVisible, matchesQuery, toQuery, type Item } from "../src/lib/search.ts";

const item: Item = {
  id: "chroma",
  text: "chroma open source vector database. embeddings and vector databases",
  level: "beginner",
  access: "open-source",
  topic: "Embeddings and vector databases",
  start: false,
  pick: true,
};

test("every word of the query must match", () => {
  assert.ok(matchesQuery(item.text, "  Vector chroma "));
  assert.ok(!matchesQuery(item.text, "chroma course"));
  assert.ok(matchesQuery(item.text, ""));
});

test("short words match only at the start of a word", () => {
  assert.ok(matchesQuery("git basics", "git"));
  assert.ok(!matchesQuery("digital books", "git"));
  assert.ok(!matchesQuery("storage and fragments", "rag"));
});

test("abbreviations also find the full term", () => {
  assert.ok(matchesQuery(item.text, "rag"));
  assert.ok(matchesQuery("course on computer vision", "cv"));
  assert.ok(!matchesQuery("visual intuition for vectors and matrices", "rag"));
});

test("symbols and other alphabets do not break the search", () => {
  assert.ok(matchesQuery("learn c++ today", "c++"));
  assert.ok(!matchesQuery(item.text, "γεια"));
  assert.ok(!matchesQuery(item.text, "(["));
});

test("filters in one group widen, different groups narrow", () => {
  const state = { ...emptyState(), level: ["beginner", "advanced"] };
  assert.ok(isVisible(item, state, []));
  assert.ok(!isVisible(item, { ...state, access: ["preview"] }, []));
  assert.ok(!isVisible(item, { ...state, start: true }, []));
  assert.ok(!isVisible(item, { ...state, saved: true }, []));
  assert.ok(isVisible(item, { ...state, saved: true, pick: true }, ["chroma"]));
});

test("a group can be skipped to count its own options", () => {
  const state = { ...emptyState(), level: ["advanced"] };
  assert.ok(!isVisible(item, state, []));
  assert.ok(isVisible(item, state, [], "level"));
});

test("the state survives a round trip through the address bar", () => {
  const state = { ...emptyState(), q: "rag & tools", topic: ["Local AI", "Data analysis"], pick: true };
  assert.deepEqual(fromQuery(toQuery(state)), state);
  assert.equal(toQuery(emptyState()), "");
});
