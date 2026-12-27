// Deterministic BotArena bidding strategy.
// Capacity is the bottleneck (24 units vs ~90 average demand), so this
// skips thin orders, bids cost plus a share of the headroom on fat ones,
// shades down when capacity is scarce, and clears capacity late.
// No randomness, no network: same input, same output bytes.
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";

function decide(order: number, size: number, ceiling: number, capacity: number, seat: number): string {
  const cost = 3 * size;
  if (size > capacity || ceiling <= cost) return "pass";
  const marginPerCapacity = (ceiling - cost) / size;
  const ordersLeft = 31 - order;
  const scarce = capacity < ordersLeft * 2;
  const endgame = order >= 26;
  const threshold = endgame ? 0.5 : 2.6;
  if (marginPerCapacity < threshold) return "pass";
  const share = endgame ? 0.45 : scarce ? 0.72 : 0.65;
  let bid = Math.floor(cost + (ceiling - cost) * share);
  if (seat === 2 && bid > cost + 1) bid -= 1;
  bid = Math.max(cost + 1, Math.min(ceiling, bid));
  return String(bid);
}

const inputDir = "/input";
const outputDir = "/output";
const files = readdirSync(inputDir).filter((name) => name.endsWith(".in"));
if (files.length !== 1) throw new Error(`expected one input file, got ${files.length}`);
const name = files[0];
const lines = readFileSync(`${inputDir}/${name}`, "utf8").trim().split("\n");
const n = Number(lines[0]);
const answers: string[] = [];
for (let i = 1; i <= n; i++) {
  const [order, size, ceiling, capacity, seat] = lines[i].trim().split(/\s+/).map(Number);
  answers.push(decide(order, size, ceiling, capacity, seat));
}
mkdirSync(outputDir, { recursive: true });
writeFileSync(`${outputDir}/${name.replace(/\.in$/, ".out")}`, answers.join("\n") + "\n");
