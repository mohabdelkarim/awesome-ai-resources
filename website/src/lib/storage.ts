/** Small values kept only in the visitor's browser. */

// Every project on the same github.io address shares one storage, so the keys need a prefix.
const PREFIX = "awesome-ai-resources:";

export function load(key: string): string[] {
  try {
    const value = JSON.parse(localStorage.getItem(PREFIX + key) ?? "[]");
    return Array.isArray(value) ? value.filter((item) => typeof item === "string") : [];
  } catch {
    return [];
  }
}

export function save(key: string, value: string[]): void {
  try {
    localStorage.setItem(PREFIX + key, JSON.stringify(value));
  } catch {
    // Storage can be full or blocked. The page still works, it just forgets.
  }
}
