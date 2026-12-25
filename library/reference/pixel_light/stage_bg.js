// stage_bg.js — BACKGROUND layer of stage.html (layer "bg"). function stBg(t, P, Q). Draws the fixed world of a place: sky, forest,
// walls, floors. No people, no props that move. Everything is drawn in daylight colours: the night is the veil of stage_obj.js.
// Places P: "motel_out" | "lobby" | "corridor" | "room_door" | "road_night". Floor line (feet) FY = 1450 in every place (below the caption band 1267..1421).
// road_night extra params: speed (px/s of the forest scroll, default 260), speed_to / speed_t / speed_dur: a smooth slow-down (the car stops).
const FY = 1450;
const U = 6; // pixel block of the world

function pxDisc(cx, cy, r, col, u = U) { for (let y = -r; y <= r; y += u) { const w = Math.sqrt(Math.max(0, r * r - y * y)); blk(cx - w, cy + y, w * 2, u, col); } }
function stars(t, n, ymax) { for (let i = 0; i < n; i++) { const x = hash(i * 2.1) * FW, y = hash(i * 5.7 + 1) * ymax, tw = 0.5 + 0.5 * Math.sin(t * 1.3 + i * 2.7); blk(Math.round(x / 6) * 6, Math.round(y / 6) * 6, 6, 6, `rgba(220,230,255,${0.25 + 0.5 * tw * hash(i + 9)})`); } }
function nightSky(t, h) { vgrad(0, 0, FW, h, [[0, "#04061a"], [0.6, "#0c1235"], [1, "#1a2252"]]); stars(t, 40, h * 0.6); }
function moon(x, y) { pglow(x, y, 380, 380, "150,175,255", 0.22, "screen"); pxDisc(x, y, 66, "#dfe8ff"); pxDisc(x - 18, y - 12, 18, "#c4cfee"); pxDisc(x + 24, y + 18, 12, "#c9d3f0"); }
function forest(off, ybase) { // flat parallax silhouettes, tinted deep blue-green (image bottoms sit below ybase and are covered by the ground)
  tinted("bg4", -off * 0.2 - 200, ybase - 692 - 60, 2, "#101a40", 0.8);
  tinted("bg3", -off * 0.35 - 300, ybase - 692 + 120, 2, "#0b1530", 0.82);
  tinted("bg2", -off * 0.6 - 300, ybase - 692 + 260, 2, "#070f22", 0.85);
}
function gravel(y0) {
  vgrad(0, y0, FW, WH - y0, [[0, "#2a2d40"], [0.3, "#1a1c2b"], [1, "#0d0e18"]]);
  for (let i = 0; i < 140; i++) { const x = hash(i * 3.3) * FW, y = y0 + 12 + hash(i * 7.1) * (WH - y0 - 30); blk(Math.round(x / 6) * 6, Math.round(y / 6) * 6, 6 + (i % 3) * 6, 6, i % 2 ? "#3a3d54" : "#171826"); }
}
function brickWall(x0, y0, w, h, base, lines) { // procedural interior/outer brick, blocks of 12 px
  blk(x0, y0, w, h, base);
  for (let y = 0; y < h; y += 24) { blk(x0, y0 + y, w, 3, lines); const off = (y / 24) % 2 ? 36 : 0; for (let x = -off; x < w; x += 72) blk(x0 + x, y0 + y, 3, 24, lines); }
}
function woodFloor(y0, c1, c2, line) {
  vgrad(0, y0, FW, WH - y0, [[0, c1], [1, c2]]);
  for (let y = y0 + 54, i = 0; y < WH; y += 54 + i * 8, i++) blk(0, y, FW, 3, line);
  for (let y = y0, i = 0, k = 0; y < WH; y += 54 + k * 8, k++) for (let x = (k % 2) * 90; x < FW; x += 180) blk(x, y, 3, 54 + k * 8, line);
}

function stBg(t, P, Q) {
  if (P === "motel_out") bgMotel(t, Q);
  else if (P === "lobby") bgLobby(t, Q);
  else if (P === "corridor" || P === "room_door") bgCorridor(t, Q, P);
  else if (P === "road_night") bgRoad(t, Q);
}

// ---- motel_out: a lonely motel by a forest road. MX0 = left edge of the building, door tile first.
const MX0 = 40, MCOLS = ["door", "win", "win", "win"], MTOP = FY - 576;
function bgMotel(t, Q) {
  nightSky(t, 900); moon(820, 300);
  forest(0, FY);
  // forest floor behind the lot
  vgrad(0, FY - 140, FW, 160, [[0, "#05091a"], [1, "#0a0f20"]]);
  // building: three rows of 32 px tiles at scale 6 (house sheet col 1 = door end, col 2 = window bay)
  MCOLS.forEach((c, i) => sprite(g, "house", MX0 + i * 192, MTOP, 6, false, c === "door" ? 32 : 64, 96, 32, 96));
  const MX1 = MX0 + MCOLS.length * 192;
  for (let i = 1; i < MCOLS.length; i++) blk(MX0 + i * 192 + 18, MTOP + 220, 150, 150, "rgba(10,14,40,0.55)"); // moonlit panes, dimmed
  blk(MX1 - 6, MTOP, 12, 576, "#1d1a22"); // end corner
  // low roof: dark clay-tile band with red eave line
  g.fillStyle = "#3a1c24"; g.beginPath(); g.moveTo(MX0 - 36, MTOP + 6); g.lineTo(MX0 + 60, MTOP - 156); g.lineTo(MX1 - 60, MTOP - 156); g.lineTo(MX1 + 36, MTOP + 6); g.closePath(); g.fill();
  for (let y = MTOP - 150; y < MTOP; y += 18) { const k = (y - (MTOP - 156)) / 156; const xl = MX0 + 60 - 96 * k, xr = MX1 - 60 + 96 * k; blk(xl, y, xr - xl, 4, "#55252d"); for (let x = xl + ((y / 18) % 2) * 24; x < xr; x += 48) blk(x, y, 4, 18, "#2a141a"); }
  blk(MX0 - 36, MTOP - 4, MX1 - MX0 + 72, 14, "#6c3038");
  gravel(FY - 8);
  blk(0, FY - 8, FW, 8, "#14151f");
}
const motelDoor = () => ({ x: MX0 + 126, top: FY - 270 }); // door centre x and top y (door sprite x 44..62 of the tile)

// ---- lobby: wallpaper, wainscot, windows, wood floor. Wall base at FY - 30.
function bgLobby(t, Q) {
  const wb = FY - 30;
  vgrad(0, 0, FW, 420, [[0, "#0a0b12"], [1, "#171923"]]); // ceiling shadow
  for (let x = 0; x < FW; x += 270) blk(x, 380, 18, 60, "#1b1a22"); // ceiling beam stubs
  blk(0, 420, FW, wb - 420, "#27403f");
  for (let x = 0; x < FW; x += 60) blk(x, 420, 30, wb - 420, "#2d4948"); // wallpaper stripes
  for (let y = 480; y < wb - 200; y += 120) for (let x = 15; x < FW; x += 120) blk(x, y + ((x / 120) % 2 ? 60 : 0), 12, 12, "#3b5c58"); // small motif
  blk(0, 420, FW, 18, "#14171d"); // cornice
  blk(0, wb - 200, FW, 200, "#3a2a22"); blk(0, wb - 200, FW, 12, "#58412f"); // wainscot + rail
  for (let x = 0; x < FW; x += 150) { blk(x + 18, wb - 168, 114, 120, "#2e211b"); blk(x + 18, wb - 168, 114, 6, "#241915"); }
  blk(0, wb - 14, FW, 14, "#1c1511"); // skirting
  woodFloor(wb, "#3b2a20", "#120d0b", "#1f1610");
  // entrance door (left) and a window with moonlight: house-sheet tiles
  sprite(g, "house", 70, wb - 288, 6, false, 44, 147, 20, 48); // wooden door
  blk(52, wb - 306, 156, 18, "#14111a"); blk(52, wb - 306, 6, 306, "#14111a"); blk(202, wb - 306, 6, 306, "#14111a");
  sprite(g, "house", 380, 700, 6, false, 66, 130, 28, 28); // window
  blk(368, 688, 192, 12, "#241a15"); blk(368, 856, 192, 12, "#241a15"); blk(368, 688, 12, 180, "#241a15"); blk(548, 688, 12, 180, "#241a15");
  blk(380, 700, 168, 168, "rgba(8,12,36,0.45)"); // window pane dimmed
}

// ---- corridor / room_door: a long hall wall, wainscot, ceiling, runner carpet. Wall base FY - 30.
function bgCorridor(t, Q, P) {
  const wb = FY - 30;
  vgrad(0, 0, FW, 460, [[0, "#06070d"], [1, "#14151d"]]);
  blk(0, 460, FW, wb - 460, "#3a2f33");
  for (let x = 0; x < FW; x += 48) blk(x, 460, 24, wb - 460, "#40343a"); // faded stripes
  blk(0, 460, FW, 16, "#15151c");
  blk(0, wb - 170, FW, 170, "#2c2123"); blk(0, wb - 170, FW, 10, "#4a3836");
  blk(0, wb - 12, FW, 12, "#1a1315");
  // floor + runner carpet
  vgrad(0, wb, FW, WH - wb, [[0, "#241b1c"], [1, "#0b0809"]]);
  blk(0, wb + 40, FW, WH - wb, "#3a1820"); vgrad(0, wb + 40, FW, WH - wb - 40, [[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0.6)"]]);
  blk(0, wb + 40, FW, 12, "#5c2a30"); blk(0, wb + 70, FW, 6, "#25100f");
  for (let x = 0; x < FW; x += 72) blk(x, wb + 100, 36, 36, "#4a2028"), blk(x + 36, wb + 136, 36, 36, "#4a2028");
}

// ---- road_night: side view, forest scrolling past, asphalt road with dashes
function bgRoad(t, Q) {
  const off = roadOffset(t, Q), RY = 1260;
  nightSky(t, 800); moon(250, 280);
  forest(off, RY - 20);
  // near tree line (pine sprite) scrolling faster
  for (let k = -1; k < 5; k++) { const x = ((k * 420 - off * 1.1) % 1680 + 1680) % 1680 - 400; pineTree(x, RY + 40, 5, "#060a18", 0.9); }
  vgrad(0, RY - 20, FW, 80, [[0, "#050810"], [1, "#0a0d18"]]);
  blk(0, RY + 50, FW, 6, "#1d2236"); // verge line
  vgrad(0, RY + 56, FW, WH - RY - 56, [[0, "#1d2030"], [0.35, "#14151f"], [1, "#0b0b12"]]); // asphalt
  for (let k = -1; k < 8; k++) blk(((k * 300 - off * 1.2) % 2400 + 2400) % 2400 - 300, RY + 330, 150, 12, "#6d6a58"); // dashes
  blk(0, RY + 640, FW, 6, "#1d2236");
}
