import { readFileSync } from "node:fs";

type Hex = `#${string}`;
interface Swatch { hex: Hex; role: string }

const { accents } = JSON.parse(
  readFileSync(new URL("../palette.json", import.meta.url), "utf8"),
) as { accents: Record<string, Swatch> };

// Print every accent as a true-color block.
const paint = (hex: Hex, text: string): string => {
  const [r, g, b] = hex.match(/[0-9a-f]{2}/gi)!.map((c) => parseInt(c, 16));
  return `\x1b[38;2;${r};${g};${b}m${text}\x1b[0m`;
};

for (const [name, { hex, role }] of Object.entries(accents)) {
  console.log(paint(hex, "███"), name.padEnd(10), hex, role);
}
