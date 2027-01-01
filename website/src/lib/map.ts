/** Geometry of the path map on the home page. The steps come from data/resources.yml. */

export type Line = "a" | "b" | "c";
interface Step { stop: string }
interface PathLike { id: string; steps: Step[] }

/** The line each path uses. The colours are --a, --b and --c in global.css. */
export const LINES: Record<string, Line> = { "zero-cost": "a", "ai-apps": "b", "ml-engineer": "c" };

const MAIN = 120;
/** Distance of each line from the middle of the shared track. */
const OFFSET: Record<Line, number> = { b: -10, a: 0, c: 10 };
/** Horizontal position of each line on the vertical map. */
const COLUMN: Record<Line, number> = { b: 14, a: 36, c: 58 };

/** Stations in learning order. x and y are positions on the wide map. */
export const STOPS: Record<string, { name: string; x: number; y: number; label: "above" | "below" }> = {
  python: { name: "Python", x: 40, y: MAIN, label: "below" },
  git: { name: "Git", x: 140, y: MAIN, label: "below" },
  apis: { name: "APIs", x: 420, y: 24, label: "above" },
  data: { name: "Data", x: 258, y: MAIN, label: "above" },
  math: { name: "Math", x: 348, y: MAIN, label: "above" },
  ml: { name: "Machine learning", x: 462, y: MAIN, label: "above" },
  nn: { name: "Neural networks", x: 602, y: MAIN, label: "above" },
  llm: { name: "Language models", x: 744, y: MAIN, label: "below" },
  rag: { name: "RAG app", x: 862, y: MAIN, label: "below" },
  agents: { name: "Agents", x: 970, y: MAIN, label: "below" },
  eval: { name: "Evaluation", x: 1080, y: MAIN, label: "below" },
  track: { name: "Experiments", x: 750, y: 212, label: "below" },
  prod: { name: "Production", x: 890, y: 212, label: "below" },
};

export const TRACKS: [Line, string][] = [
  ["b", `M40 ${MAIN - 10}H172L244 24H612L698 ${MAIN - 10}H1080`],
  ["a", `M40 ${MAIN}H862`],
  ["c", `M40 ${MAIN + 10}H622L704 212H890`],
];

const order = Object.keys(STOPS);

/** Return what is wrong when the data and the drawing no longer agree. */
export function checkPaths(paths: PathLike[]): string[] {
  const found: string[] = [];
  for (const path of paths) {
    if (!LINES[path.id]) found.push(`path ${path.id} has no line in LINES`);
    const places = path.steps.map((step) => order.indexOf(step.stop));
    path.steps.forEach((step, i) => {
      if (places[i] < 0) found.push(`${path.id}: stop ${step.stop} is not in STOPS`);
    });
    if (places.some((place, i) => i > 0 && place <= places[i - 1])) {
      found.push(`${path.id}: steps are not in the order of STOPS`);
    }
  }
  return found;
}

const pathsAt = <P extends PathLike>(paths: P[], stop: string) =>
  paths.filter((path) => path.steps.some((step) => step.stop === stop));

export function stations<P extends PathLike>(paths: P[]) {
  return order.filter((stop) => pathsAt(paths, stop).length).map((stop) => {
    const on = pathsAt(paths, stop);
    const { x, y, name, label } = STOPS[stop];
    const offsets = y === MAIN ? on.map((path) => OFFSET[LINES[path.id]]) : [0];
    const top = y + Math.min(...offsets) - 9;
    return {
      stop, name, x, top,
      height: Math.max(...offsets) - Math.min(...offsets) + 18,
      textY: label === "above" ? y - 28 : y + 42,
      paths: on.map((path) => path.id),
    };
  });
}

export function rows<P extends PathLike>(paths: P[]) {
  const used = order.filter((stop) => pathsAt(paths, stop).length);
  const spans = TRACKS.map(([line]) => {
    const path = paths.find((candidate) => LINES[candidate.id] === line)!;
    const places = path.steps.map((step) => used.indexOf(step.stop));
    return { line, first: Math.min(...places), last: Math.max(...places) };
  });
  return used.map((stop, i) => {
    const on = pathsAt(paths, stop);
    const columns = on.map((path) => COLUMN[LINES[path.id]]);
    const left = Math.min(...columns);
    return {
      stop,
      name: STOPS[stop].name,
      left: left - 8,
      width: Math.max(...columns) - left + 16,
      paths: on.map((path) => path.id),
      tracks: spans.filter((span) => i >= span.first && i <= span.last).map((span) => ({
        line: span.line,
        x: COLUMN[span.line],
        from: i === span.first ? "middle" : "top",
        to: i === span.last ? "middle" : "bottom",
      })),
    };
  });
}
