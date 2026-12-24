# The sheets of small pictures the page paints for goods in stores (src/js/53_interior_goods.js): covers of books, their backs, boxes of toys and games, screens, cartons, prints, headings over shelves. One sheet is one picture, so that a wall of three hundred books costs nothing in the pack and one picture in memory.
# Here stands which part of a sheet is what; the page has the same table (SHEETS). Rows from the top: (name, how many side by side, how high in dots)
W = 2048
SHEETS = {
    'st_covers': [('cover', 8, 384)] * 5,                                                                                                          # 40 books, 2 : 3. Rows: novels, crime and wonder, cooking travel nature, children, comics and notebooks
    'st_spines': [('spine', 64, 256)] * 4,                                                                                                         # 256 backs, 1 : 8
    'st_boxes': [('brick', 5, 282)] * 2 + [('game', 8, 256)] * 2 + [('doll', 10, 292)] + [('puzzle', 7, 225)] * 2 + [('blind', 12, 230)],          # sets of bricks 1.45 : 1, games square, tall boxes 0.7 : 1, puzzles 1.3 : 1, small boxes with a surprise 0.74 : 1
    'st_screens': [('phone', 9, 480), ('tablet', 4, 392), ('laptop', 3, 440), ('watch', 12, 224)],                                                 # what stands on screens: 0.474 : 1, 1.31 : 1, 1.55 : 1, 0.76 : 1
    'st_cartons': [('carton', 12, 256)] * 4,                                                                                                       # 48 cartons of small things for phones and computers, 2 : 3
    'st_prints': [('print', 8, 256)] * 4,                                                                                                          # 32 square prints: two rows of calendars, a row of cards, a row of tins and jars
    'st_words': [('word', 2, 128)] * 16,                                                                                                           # 32 headings, 8 : 1
}


def size(sheet): return W, sum(r[2] for r in SHEETS[sheet])


def cells(sheet):      # -> { name: [(u0, v0, u1, v1), ...] }, numbered from left to right and from the top down, two dots smaller all round so that no neighbor shows at the edge
    w, h = size(sheet); y, out = 0, {}
    for name, n, high in SHEETS[sheet]:
        out.setdefault(name, []).extend(((i * w / n + 2) / w, 1 - (y + high - 2) / h, ((i + 1) * w / n - 2) / w, 1 - (y + 2) / h) for i in range(n)); y += high
    return out


def slot(K, sheet, rough=0.45, glow=0): w, h = size(sheet); return K.slot(sheet, w / 853, h / 853, rough, glow)      # (853 dots to the meter: with that size the page paints it 2048 dots wide)
