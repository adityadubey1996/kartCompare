import type { CompareResult } from "./types";

// Sample result for ?demo=1 — lets you (and us) view the results screen without
// running a real scrape. Enough items to overflow the viewport so scrolling is
// exercised. Numbers are illustrative only.
//
// The Magnum row demonstrates the multipack guard: a "5 x 70 ml" cart line where
// two platforms only had single 70 ml units → shown as "uncertain", excluded
// from savings (no fake "cheapest").

type Plat = "blinkit" | "zepto" | "swiggy" | "bigbasket";
const PLATS: Plat[] = ["blinkit", "zepto", "swiggy", "bigbasket"];

interface DemoCell {
  name: string;
  price: string;
  mrp: string;
  quantity: string;
  in_stock: boolean;
  eta: string;
  platform: string;
  status: "ok" | "uncertain" | "out_of_stock";
  match_confidence: number | null;
}

export const DEMO_RESULT: CompareResult = {
  cheapest_platform: "zepto",
  total_savings: 184,
  savings_reliable: true,
  totals: { blinkit: 1247, zepto: 1063, swiggy: 1189, bigbasket: 1199 },
  items: [
    mk("Amul Salted Butter", "500 g", 2, "zepto", 9, [114, 109, 118, 112], [1, 1, 1, 0]),
    mk("Red Bull Energy Drink", "250 ml", 4, "swiggy", 40, [145, 150, 135, 140]),
    magnum(),
    mk("Maggi Masala Noodles", "70 g", 6, "bigbasket", 12, [14, 15, 14, 12]),
    mk("Farm Fresh Eggs", "12 pack", 1, "blinkit", 15, [89, 95, 99, 104]),
    mk("Cadbury Dairy Milk Silk", "60 g", 3, "zepto", 18, [88, 75, 85, 80]),
    mk("Sprite", "750 ml", 2, "bigbasket", 20, [55, 58, 59, 45], [0, 1, 1, 1]),
    mk("Tata Salt", "1 kg", 1, "blinkit", 4, [28, 30, 29, 31]),
    mk("Aashirvaad Atta", "5 kg", 1, "zepto", 22, [285, 263, 279, 270]),
    mk("Amul Gold Milk", "500 ml", 4, "swiggy", 8, [35, 36, 33, 34]),
    mk("Nescafé Classic Coffee", "100 g", 1, "bigbasket", 30, [320, 310, 315, 290]),
    mk("Onions", "1 kg", 2, "blinkit", 10, [40, 44, 48, 45]),
  ],
};

function mk(
  name: string,
  qd: string,
  qty: number,
  cheapest: Plat,
  savings: number,
  prices: [number, number, number, number],
  stock: [number, number, number, number] = [1, 1, 1, 1],
) {
  return {
    item_name: name,
    quantity_desc: qd,
    qty,
    cheapest,
    savings,
    prices: Object.fromEntries(
      PLATS.map((p, i): [string, DemoCell] => [
        p,
        {
          name: `${name} ${qd}`,
          price: `₹${prices[i]}`,
          mrp: "",
          quantity: qd,
          in_stock: stock[i] === 1,
          eta: p === "bigbasket" ? "10 min" : "",
          platform: p,
          status: stock[i] === 1 ? "ok" : "out_of_stock",
          match_confidence: 0.72,
        },
      ]),
    ),
  };
}

// A multipack line where only some platforms have an equivalent pack.
function magnum() {
  const cells: Record<string, DemoCell | null> = {
    blinkit: cell("Magnum Choco Truffle (Pack of 5)", "5 x 70 ml", "₹360", "ok", 0.71),
    zepto: cell("Magnum Chocolate Truffle 5x70ml", "5 x 70 ml", "₹340", "ok", 0.69),
    swiggy: cell("Magnum Chocolate Truffle", "70 ml", "", "uncertain", 0.05),
    bigbasket: cell("Magnum Chocolate Truffle", "70 ml", "", "uncertain", 0.05),
  };
  return {
    item_name: "Kwality Wall's Magnum Choco Truffle",
    quantity_desc: "5 x 70 ml",
    qty: 1,
    cheapest: "zepto" as Plat,
    savings: 20,
    prices: cells,
  };
}

function cell(
  name: string,
  quantity: string,
  price: string,
  status: "ok" | "uncertain" | "out_of_stock",
  conf: number,
): DemoCell {
  return {
    name,
    price,
    mrp: "",
    quantity: status === "uncertain" ? "" : quantity,
    in_stock: status !== "out_of_stock",
    eta: "",
    platform: "",
    status,
    match_confidence: conf,
  };
}
