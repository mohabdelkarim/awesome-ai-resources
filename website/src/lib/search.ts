/** Search and filter rules of the library page. No DOM here, so they can be tested. */

export interface Item {
  id: string;
  /** Everything that can be searched, in lower case. */
  text: string;
  level: string;
  access: string;
  topic: string;
  /** Needs no prior knowledge. */
  start: boolean;
  pick: boolean;
}

export const GROUPS = ["level", "access", "topic"] as const;
export const FLAGS = ["start", "pick", "saved"] as const;
export type Group = (typeof GROUPS)[number];
export type Flag = (typeof FLAGS)[number];
export type State = { q: string } & Record<Group, string[]> & Record<Flag, boolean>;

/** Abbreviations people type, and a term the matching entries use. */
const ALSO: Record<string, string> = {
  rag: "vector database",
  llm: "language model",
  cv: "computer vision",
  nlp: "language",
};

export const emptyState = (): State => ({
  q: "", level: [], access: [], topic: [], start: false, pick: false, saved: false,
});

export function matchesQuery(text: string, query: string): boolean {
  return query.toLowerCase().trim().split(/\s+/).every((word) => {
    if (!word) return true;
    if (ALSO[word] && text.includes(ALSO[word])) return true;
    // "rag" should not find "storage", so short plain words must start a word.
    if (/^[a-z0-9]{1,3}$/.test(word)) return new RegExp(`(^|[^a-z0-9])${word}`).test(text);
    return text.includes(word);
  });
}

export function isVisible(item: Item, state: State, saved: string[], skip?: Group): boolean {
  return (
    matchesQuery(item.text, state.q) &&
    GROUPS.every((g) => g === skip || !state[g].length || state[g].includes(item[g])) &&
    (!state.start || item.start) &&
    (!state.pick || item.pick) &&
    (!state.saved || saved.includes(item.id))
  );
}

export function fromQuery(query: string): State {
  const params = new URLSearchParams(query);
  const state = emptyState();
  state.q = params.get("q") ?? "";
  for (const group of GROUPS) state[group] = params.getAll(group);
  for (const flag of FLAGS) state[flag] = params.has(flag);
  return state;
}

export function toQuery(state: State): string {
  const params = new URLSearchParams();
  if (state.q.trim()) params.set("q", state.q);
  for (const group of GROUPS) for (const value of state[group]) params.append(group, value);
  for (const flag of FLAGS) if (state[flag]) params.set(flag, "1");
  return params.toString();
}
