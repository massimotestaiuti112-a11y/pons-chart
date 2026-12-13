// Live order books from Coinbase's public level2_batch feed.
// Keeps best bid / best ask per product; the mid price moves several times a second.
const Books = {};

function bookApply(m) {
  if (m.type === "snapshot") {
    const b = { bids: new Map(), asks: new Map() };
    m.bids.forEach(([p, s]) => b.bids.set(p, +s));
    m.asks.forEach(([p, s]) => b.asks.set(p, +s));
    Books[m.product_id] = b;
    return m.product_id;
  }
  if (m.type === "l2update") {
    const b = Books[m.product_id];
    if (!b) return null;
    m.changes.forEach(([side, p, s]) => {
      const map = side === "buy" ? b.bids : b.asks;
      if (+s === 0) map.delete(p); else map.set(p, +s);
    });
    return m.product_id;
  }
  return null;
}

function bookTop(product) {
  const b = Books[product];
  if (!b || !b.bids.size || !b.asks.size) return null;
  let bid = -Infinity, ask = Infinity, bk, ak;
  for (const p of b.bids.keys()) { const v = +p; if (v > bid) { bid = v; bk = p; } }
  for (const p of b.asks.keys()) { const v = +p; if (v < ask) { ask = v; ak = p; } }
  return { bid, ask, mid: (bid + ask) / 2, bidSize: b.bids.get(bk), askSize: b.asks.get(ak) };
}
