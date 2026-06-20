import type { Platform } from "./types";

export const COLORS = {
  bg: "#0D0F14",
  surface: "#14171F",
  textPrimary: "#F1F5F9",
  textMuted: "#64748B",
  textFaint: "#374151",
  green: "#22C55E",
  greenBright: "#34D399",
  danger: "#EF4444",
  gold: "#F59E0B",
} as const;

export const PLATFORMS: Platform[] = ["blinkit", "zepto", "swiggy", "bigbasket"];

export const P_NAMES: Record<Platform, string> = {
  blinkit: "Blinkit",
  zepto: "Zepto",
  swiggy: "Swiggy",
  bigbasket: "BigBasket",
};

export const P_FULL_NAMES: Record<Platform, string> = {
  blinkit: "Blinkit",
  zepto: "Zepto",
  swiggy: "Swiggy Instamart",
  bigbasket: "BigBasket",
};

export const P_COLORS: Record<Platform, string> = {
  blinkit: "#F9E000",
  zepto: "#8B5CF6",
  swiggy: "#FC8019",
  bigbasket: "#84CC16",
};

export const P_TEXT: Record<Platform, string> = {
  blinkit: "#1a1a1a",
  zepto: "#fff",
  swiggy: "#fff",
  bigbasket: "#1a1a1a",
};

export const P_INIT: Record<Platform, string> = {
  blinkit: "B",
  zepto: "Z",
  swiggy: "S",
  bigbasket: "BB",
};

export const SANS = "'Plus Jakarta Sans', sans-serif";
export const MONO = "'JetBrains Mono', monospace";

// A small emoji guesser so item rows feel alive even though the backend
// doesn't return emojis. Falls back to a cart glyph.
const EMOJI_RULES: [RegExp, string][] = [
  [/butter|ghee/i, "🧈"],
  [/milk|lassi|curd|dahi|yogurt|paneer/i, "🥛"],
  [/egg/i, "🥚"],
  [/bread|bun|pav/i, "🍞"],
  [/chocolate|dairy milk|silk|kitkat/i, "🍫"],
  [/noodle|maggi|pasta/i, "🍜"],
  [/chips|lays|kurkure|namkeen/i, "🥔"],
  [/coffee|nescaf|bru/i, "☕"],
  [/tea|chai/i, "🍵"],
  [/water|bisleri|kinley/i, "💧"],
  [/cola|coke|pepsi|sprite|fanta|soda|soft drink/i, "🥤"],
  [/red bull|energy drink|monster/i, "🐂"],
  [/juice|tropicana|real/i, "🧃"],
  [/onion/i, "🧅"],
  [/tomato/i, "🍅"],
  [/potato|aloo/i, "🥔"],
  [/banana/i, "🍌"],
  [/apple/i, "🍎"],
  [/rice|atta|flour|wheat/i, "🌾"],
  [/oil|sunflower|mustard/i, "🛢️"],
  [/sugar|salt/i, "🧂"],
  [/soap|shampoo|head & shoulders|detergent|surf/i, "🧴"],
  [/biscuit|cookie|oreo|parle/i, "🍪"],
  [/ice cream|kulfi/i, "🍨"],
];

export function emojiFor(name: string): string {
  for (const [re, emoji] of EMOJI_RULES) if (re.test(name)) return emoji;
  return "🛒";
}
