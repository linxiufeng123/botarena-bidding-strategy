// Deterministic BotArena bidding strategy.
//
// Capacity is the bottleneck: a bot holds 24 units while 30 orders
// demand about 90 on average. So this strategy does not chase volume.
// It passes on thin orders, bids cost plus a share of the headroom on
// fat ones, shades its bid up when capacity is scarce, and spends
// leftover capacity more freely near the end of a duel. Seat 2 bids
// one point lower when it can, because seat 1 wins equal bids.
// No randomness and no network: the same input always yields the
// same output bytes. Malformed rows pass instead of bidding NaN.
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";

const COST_PER_CAPACITY = 3;
const THIN_MARGIN = 2.6;
const ENDGAME_MARGIN = 0.5;

function decide(
  order: number,
  size: number,
  ceiling: number,
  capacity: number,
  seat: number,
): string {
  const cost = COST_PER_CAPACITY * size;
  if (size > capacity || ceiling <= cost) return "pass";
  const marginPerCapacity = (ceiling - cost) / size;
  const ordersLeft = 31 - order;
  const scarce = capacity < ordersLeft * 2;
  const endgame = order >= 26;
  const threshold = endgame ? ENDGAME_MARGIN : THIN_MARGIN;
  if (marginPerCapacity < threshold) return "pass";
  const share = endgame ? 0.45 : scarce ? 0.72 : 0.65;
  let bid = Math.floor(cost + (ceiling - cost) * share);
  if (seat === 2 && bid > cost + 1) bid -= 1;
  bid = Math.max(cost + 1, Math.min(ceiling, bid));
  return String(bid);
}

const inputDir = process.env.MAKEFUN_INPUT_DIR ?? "/input";
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const files = readdirSync(inputDir).filter((name) => name.endsWith(".in"));
if (files.length !== 1) {
  throw new Error(`expected one input file, got ${files.length}`);
}
const name = files[0];
const lines = readFileSync(`${inputDir}/${name}`, "utf8").trim().split("\n");
const count = Number(lines[0]);
if (!Number.isInteger(count) || lines.length < count + 1) {
  throw new Error(`input declares ${lines[0]} moments but holds fewer lines`);
}
const answers: string[] = [];
for (let i = 1; i <= count; i++) {
  const parts = lines[i].trim().split(/\s+/).map(Number);
  if (parts.length < 5 || parts.some((part) => !Number.isFinite(part))) {
    answers.push("pass");
  } else {
    answers.push(decide(parts[0], parts[1], parts[2], parts[3], parts[4]));
  }
}
mkdirSync(outputDir, { recursive: true });
writeFileSync(
  `${outputDir}/${name.replace(/\.in$/, ".out")}`,
  answers.join("\n") + "\n",
);
