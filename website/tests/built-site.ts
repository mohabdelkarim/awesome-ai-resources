/** Checks the finished pages in dist/. Run "npm run build" first. */
import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { parse } from "yaml";

const BASE = "/awesome-ai-resources/";
const dist = fileURLToPath(new URL("../dist/", import.meta.url));
const pages = new Map(
  readdirSync(dist, { recursive: true, encoding: "utf8" })
    .filter((file) => file.endsWith(".html"))
    .map((file) => [file.replaceAll("\\", "/"), readFileSync(join(dist, file), "utf8")]),
);
const data = parse(readFileSync(new URL("../../data/resources.yml", import.meta.url), "utf8"));
const collect = (node: any): any[] => [...(node.resources ?? []), ...(node.sections ?? []).flatMap(collect)];
const resources = collect(data);
const attributes = (html: string, name: string) =>
  [...html.matchAll(new RegExp(`\\s${name}="([^"]*)"`, "g"))].map((match) => match[1].replaceAll("&amp;", "&").replaceAll("&#38;", "&"));

test("the library lists every resource once", () => {
  const ids = attributes(pages.get("library/index.html")!, "data-id");
  assert.deepEqual(ids, resources.map((resource) => resource.id));
});

test("every path has a page with all of its steps", () => {
  for (const path of data.paths) {
    const html = pages.get(`paths/${path.id}/index.html`);
    assert.ok(html, path.id);
    for (const step of path.steps) assert.ok(html.includes(`<li id="${step.stop}"`), `${path.id} ${step.stop}`);
  }
});

test("links inside the site lead to a page and a place that exist", () => {
  for (const [file, html] of pages) {
    for (const href of [...attributes(html, "href"), ...attributes(html, "src"), ...attributes(html, "action")]) {
      if (href.startsWith("https://")) continue;
      const [address, hash] = href.split("#");
      const target = address.split("?")[0];
      assert.ok(!target || target.startsWith(BASE), `${file}: ${href} leaves the site folder`);
      const path = target ? target.slice(BASE.length) : file;
      const found = path === "" || path.endsWith("/") ? `${path}index.html` : path;
      assert.ok(existsSync(join(dist, found)), `${file}: ${href} does not exist`);
      if (hash) assert.ok(pages.get(found)!.includes(`id="${hash}"`), `${file}: ${href} has no target`);
    }
  }
});

test("pages load nothing from other sites", () => {
  for (const [file, html] of pages) {
    const loaded = [...html.matchAll(/<(?:script|img|iframe)[^>]*\ssrc="(https?:[^"]+)"|<link[^>]*rel="(?:stylesheet|preconnect|preload)"[^>]*href="(https?:[^"]+)"/g)];
    assert.deepEqual(loaded.map((match) => match[0]), [], file);
  }
});

test("every page has one title, description and main heading", () => {
  for (const [file, html] of pages) {
    for (const pattern of [/<title>[^<]+<\/title>/g, /<meta name="description" content="[^"]+"/g, /<h1>/g]) {
      assert.equal(html.match(pattern)?.length, 1, `${file} ${pattern}`);
    }
  }
});
