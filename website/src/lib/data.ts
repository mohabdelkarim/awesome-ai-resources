/** The resource list, read from data/resources.yml when the site is built. */
import { parse } from "yaml";
import raw from "../../../data/resources.yml?raw";
import { checkPaths } from "./map.ts";

export interface Resource {
  id: string;
  name: string;
  url: string;
  description: string;
  level: "beginner" | "intermediate" | "advanced";
  access: "free" | "open-source" | "free-tier" | "partly-free" | "preview";
  requires: string[];
  pick?: boolean;
  topic: string;
}
export interface Path {
  id: string;
  name: string;
  goal: string;
  needs: string[];
  checked?: string;
  steps: { title: string; stop: string; text: string; resources: string[] }[];
}
interface Section {
  title: string;
  short_title?: string;
  resources?: Omit<Resource, "topic">[];
  sections?: Section[];
}

const data = parse(raw) as { paths: Path[]; sections: Section[] };

const collect = (section: Section, topic: string): Resource[] => [
  ...(section.resources ?? []).map((resource) => ({ ...resource, topic })),
  ...(section.sections ?? []).flatMap((child) => collect(child, topic)),
];

export const resources = data.sections.flatMap((top) =>
  (top.sections ?? []).flatMap((section) => collect(section, section.short_title ?? section.title)),
);
export const byId = new Map(resources.map((resource) => [resource.id, resource]));
export const topics = [...new Set(resources.map((resource) => resource.topic))];
export const paths = data.paths;

const mismatches = checkPaths(paths);
if (mismatches.length) throw new Error(`Update website/src/lib/map.ts:\n${mismatches.join("\n")}`);

export const LEVELS = { beginner: "Beginner", intermediate: "Intermediate", advanced: "Advanced" };
/** fill is how much of the circle is filled: what you get without paying. */
export const ACCESS = {
  free: { name: "Free", text: "All of the material is free.", fill: "full" },
  "open-source": { name: "Open source", text: "Software you can run yourself for free.", fill: "full" },
  "free-tier": { name: "Free tier", text: "A hosted service with a free plan or allowance. Limits can change.", fill: "half" },
  "partly-free": { name: "Partly free", text: "Useful free material. The rest is paid.", fill: "half" },
  preview: { name: "Preview only", text: "Just a sample. The full course is paid.", fill: "none" },
};

export const REPO = "https://github.com/mohabdelkarim/awesome-ai-resources";
/** A link inside the site, which is served from a subfolder. */
export const link = (path = "") => `${import.meta.env.BASE_URL.replace(/\/$/, "")}/${path}`;
