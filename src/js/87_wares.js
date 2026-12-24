// =====================================================================================
// Clothes stores: what hangs on the racks, trying it on, buying it. And going through the clothes one has, in front of a mirror at home.
//
// What can be bought (GOODS) are pieces of the wardrobe (AVATAR.ITEMS) in the colors a store has them in. A room says with its marks where racks, shelves, mannequins, fitting rooms and the till are; which pieces are there
// goes by the store's name, so that it has the same things every time. What hangs on the racks are copies of a few garments made for the room (tools/rooms/garments); they get the colors of what is for sale.
//   A rack is looked through piece by piece: each comes off the rail to where it can be seen. What one likes is taken along to a fitting room, or bought there and then. What is not paid for stays in the store.
//   In the story it costs what it would (CITY.spend), in free driving it is on the house. What was bought is kept in STORE.d.wares and can be worn anywhere from then on: pieces with shop: true only then.
//
//   WARES.dress({ from, title, see, turn, done })     goes through clothes, at the right of the screen, and puts them on the player as one goes -> { close(), wide }. from: 'mine' (all that the player has) or a list of pieces
//                                  ({ g, c }); see(part): which part of the figure it is about; turn(rad): the player wants to see another side; done(changed): it was closed. The figure and the camera are the caller's.
//                                  While it is open the keys are its own (WARES.dressing)
//   WARES.has(field, id)           whether that piece of the wardrobe may be worn: all that no store sells, and what was bought. WARES.where(field, id): which stores have it, in words
//   WARES.owned()                  what was bought, the newest first: [{ g, c }, ...]
//   WARES.on                       the player is busy with clothes: '' 'look' 'fit' 'try'
//   What is not worn (a book, a box of chocolates, a pan) is taken in hand, looked at and paid for in the same way: a rack then says in `holds` what the thing is called and what it costs, [thing of the library, x, y, z, color, name, price].
//   Shoes, bags, hats, glasses, earrings and watches need no fitting room: they are tried on before the nearest mirror (or where one stands), one after the other
// =====================================================================================
const WARES = (() => {
  // ----------------------------------------------------------------------------- what there is
  // Each: its name, which field of the character it is and which item, what it costs, how it hangs in the store (the name of a garment of the room, without 'hung_' or 'ware_'), which stores have it (b: the finer ones, s: sport and street),
  // its colors ([name, color, second color, more to put on with it]), and what else goes with it
  const GOODS = [], BYID = new Map(), C2 = { topC: 'top2', coatC: 'coat2', legsC: 'legs2', shoesC: 'shoes2', bagC: 'bag2', hatC: 'hat2', neckC: 'neck2' };
  const white = ['White', 0xf4f2ec], cream = ['Cream', 0xe9dfc9], sand = ['Sand', 0xcdb899], camel = ['Camel', 0xb08a5e], tan = ['Tan', 0xa06b43], brown = ['Brown', 0x5b3d2a], rust = ['Rust', 0x9a4a2c], wine = ['Wine', 0x5e2230], rose = ['Rose', 0xc99a96], sky = ['Sky blue', 0xa9c0d6], blue = ['Blue', 0x3d5f8f], navy = ['Navy', 0x1f2a40], moss = ['Moss', 0x5d6b4a], pine = ['Dark green', 0x24382c], gray = ['Gray', 0x8c8d8e], coal = ['Charcoal', 0x35373b], black = ['Black', 0x17181b], gold = ['Ochre', 0xb98a32], teal = ['Teal', 0x1f5a5c], pink = ['Pink', 0xe58fb0], indigo = ['Indigo', 0x2b3f63], faded = ['Faded blue', 0x6f8fb3], stone = ['Stone', 0xb9b2a3], orange = ['Orange', 0xd0632a], lime = ['Lime', 0xb7cc3a], red = ['Red', 0xa8262c], yellow = ['Yellow', 0xdfb23c], lilac = ['Lilac', 0xa99ac4], mint = ['Mint', 0xa9cdb8], olive = ['Olive', 0x4d4f34], silver = ['Light gray', 0xc3c5c6], royal = ['Royal blue', 0x2547a0], plum = ['Plum', 0x5b3a58];
  function good(id, name, key, item, price, hang, at, cols, set) { if (!AVATAR.ITEMS[key] || !AVATAR.ITEMS[key][item]) return; const g = { id, name, key, item, price, hang, at, cols, set: set || {} }; GOODS.push(g); BYID.set(id, g); }
  good('poplin', 'Poplin shirt', 'top', 'shirt', 95, 'shirt', 'b', [white, sky, rose, navy, coal]);
  good('stripe', 'Striped shirt', 'top', 'shirt', 105, 'stripe', 'b', [['White and blue', 0xf0efe9, 0x5f7fa8], ['Sky and white', 0xa9c0d6, 0xf4f2ec]], { pattern: 'stripes' });
  good('blouse', 'Silk blouse', 'top', 'blouse', 160, 'blouse', 'b', [cream, moss, wine, black, rose, teal]);
  good('merino', 'Merino sweater', 'top', 'sweater', 130, 'knit', 'b', [cream, camel, navy, wine, gray, pine, rust]);
  good('roll', 'Fine turtleneck', 'top', 'turtle', 120, 'roll', 'b', [black, cream, coal, camel, wine]);
  good('cable', 'Cable sweater', 'top', 'cable', 185, 'cable', 'b', [cream, navy, stone, pine, rust]);
  good('polo', 'Cotton polo', 'top', 'polo', 80, 'tee', 'bs', [white, navy, pine, wine]);
  good('daydress', 'Day dress', 'top', 'dress', 190, 'dress', 'b', [navy, wine, moss, black, rust]);
  good('slip', 'Silk slip dress', 'top', 'slip', 280, 'slip', 'b', [wine, ['Champagne', 0xd9c3a0], black, pine, rose]);
  good('wrap', 'Wrap dress', 'top', 'wrap', 240, 'dress', 'b', [teal, rust, navy, black]);
  good('longcoat', 'Long wool coat', 'coat', 'longcoat', 390, 'coat', 'b', [camel, black, gray, navy]);
  good('overcoat', 'Double-breasted overcoat', 'coat', 'overcoat', 560, 'coat', 'b', [camel, navy, coal, stone]);
  good('trench', 'Trench coat', 'coat', 'trench', 460, 'coat', 'b', [sand, stone, black, moss]);
  good('peacoat', 'Pea coat', 'coat', 'peacoat', 340, 'coat', 'b', [navy, black, coal]);
  good('teddy', 'Teddy coat', 'coat', 'teddy', 320, 'coat', 'b', [cream, camel, brown, rose]);
  good('blazer', 'Wool blazer', 'coat', 'blazer', 320, 'blazer', 'b', [navy, coal, black, sand, moss, wine]);
  good('tux', 'Dinner jacket', 'coat', 'tux', 620, 'blazer', 'b', [black, ['Midnight blue', 0x151c2e], ['Ivory', 0xe6dcc4], wine]);
  good('suit', 'Dress pants', 'legs', 'suit', 170, 'trousers', 'b', [navy, coal, black, gray, sand]);
  good('chinos', 'Cotton chinos', 'legs', 'chinos', 95, 'trousers', 'b', [sand, moss, navy, stone, brown]);
  good('palazzo', 'Wide pleated pants', 'legs', 'palazzo', 190, 'trousers', 'b', [cream, black, camel, navy, pine]);
  good('midi', 'Satin skirt', 'legs', 'midi', 150, 'skirt', 'b', [['Champagne', 0xd9c3a0], pine, wine, black, rust]);
  good('pleated', 'Pleated skirt', 'legs', 'pleated', 130, 'skirt', 'b', [navy, wine, camel, black]);
  good('mini', 'Short skirt', 'legs', 'mini', 85, 'skirt', 'b', [black, camel, wine, gray]);
  good('leatherskirt', 'Leather skirt', 'legs', 'leatherskirt', 290, 'skirt', 'b', [black, brown, wine, tan]);
  good('pencil', 'Pencil skirt', 'legs', 'pencil', 140, 'skirt', 'b', [black, navy, coal, camel]);
  good('loafers', 'Leather loafers', 'shoes', 'loafers', 210, 'loafers', 'b', [['Brown', 0x4a2a1c, 0x1c1512], ['Black', 0x17181b, 0x17181b], ['Wine', 0x4d1f24, 0x1c1512]]);
  good('oxfords', 'Oxford shoes', 'shoes', 'dress', 260, 'oxfords', 'b', [['Black', 0x17181b, 0x17181b], ['Dark brown', 0x3a2016, 0x1a1412], ['Tan', 0x8a5a34, 0x2a1c14]]);
  good('ankle', 'Ankle boots', 'shoes', 'ankle', 240, 'ankle', 'b', [['Black', 0x17181b, 0x17181b], ['Brown', 0x4a2e1f, 0x1a1412], ['Suede sand', 0xa98b66, 0x2a211b]]);
  good('flats', 'Ballet flats', 'shoes', 'flats', 130, 'flats', 'b', [['Black', 0x17181b, 0x17181b], ['Nude', 0xc9a284, 0x3a2a20], ['Wine', 0x5e2230, 0x2a1518]]);
  good('heels', 'Pumps', 'shoes', 'heels', 270, 'heels', 'b', [['Black', 0x17181b, 0x17181b], ['Nude', 0xc9a284, 0x3a2a20], ['Red', 0x9a1f26, 0x17181b]]);
  good('chunky', 'Lug-sole boots', 'shoes', 'chunky', 260, 'chunky', 'bs', [['Black', 0x17181b, 0x17181b], ['Brown', 0x4a2e1f, 0x1a1412], ['Cream', 0xe0d6c0, 0x2a2622]]);
  good('tall', 'Tall boots', 'shoes', 'tall', 420, 'tall', 'b', [['Black', 0x17181b, 0x17181b], ['Brown', 0x4a2e1f, 0x1a1412]]);
  good('tote', 'Canvas tote', 'bag', 'tote', 65, 'tote', 'b', [tan, black, wine, pine]);
  good('handbag', 'Top-handle bag', 'bag', 'handbag', 420, 'handbag', 'b', [black, tan, wine, cream]);
  good('messenger', 'Messenger bag', 'bag', 'messenger', 180, 'messenger', 'b', [brown, black, moss]);
  good('wide', 'Wide-brim hat', 'hat', 'wide', 110, 'hat_wide', 'b', [camel, black, stone]);
  good('fedora', 'Felt fedora', 'hat', 'fedora', 130, 'hat_fedora', 'b', [coal, camel, brown, navy]);
  good('beret', 'Wool beret', 'hat', 'beret', 55, 'hat_beret', 'b', [black, wine, cream, navy]);
  good('flatcap', 'Flat cap', 'hat', 'flat', 65, 'hat_flat', 'b', [gray, brown, moss]);
  good('scarf', 'Wool scarf', 'neck', 'scarf', 75, 'scarf', 'b', [camel, gray, wine, navy, cream]);
  good('tie', 'Silk tie', 'neck', 'tie', 70, 'tie', 'b', [navy, wine, pine, gold]);
  good('tee', 'Heavy T-shirt', 'top', 'tee', 35, 'tee', 's', [white, black, gray, navy, rust, moss]);
  good('longtee', 'Long-sleeved T-shirt', 'top', 'longtee', 45, 'tee', 's', [white, black, moss, stone]);
  good('hoodie', 'Hoodie', 'top', 'hoodie', 75, 'hoodie', 's', [gray, black, pink, navy, moss, cream]);
  good('jersey', 'Team jersey', 'top', 'jersey', 90, 'tee', 's', [['Green and gold', 0x1f4f38, 0xd9b04a], ['Navy and white', 0x1f2a40, 0xf4f2ec]]);
  good('flannel', 'Flannel shirt', 'top', 'flannel', 70, 'flannel', 's', [['Red and black', 0xa32a2c, 0x1c1d22], ['Green and navy', 0x2f5a44, 0x1f2a40]]);
  good('tank', 'Running tank', 'top', 'tank', 32, 'tee', 's', [teal, black, lime, white]);
  good('crop', 'Crop top', 'top', 'crop', 35, 'tee', 's', [black, white, pink]);
  good('zip', 'Zip hoodie', 'coat', 'ziphoodie', 85, 'hoodie', 's', [gray, black, navy, pine]);
  good('track', 'Track jacket', 'coat', 'track', 95, 'jacket', 's', [['Navy and white', 0x1f2a40, 0xf4f2ec], ['Black and white', 0x17181b, 0xf4f2ec], ['Green and cream', 0x24382c, 0xe9dfc9], ['Red and white', 0xa32a2c, 0xf4f2ec]]);
  good('denim', 'Denim jacket', 'coat', 'denimjacket', 120, 'trucker', 's', [faded, indigo, black]); if (BYID.has('denim')) BYID.get('denim').also = 'jacket';      // (also: where zipped jackets hang, one of these may hang as well)
  good('bomber', 'Bomber jacket', 'coat', 'bomber', 150, 'jacket', 's', [moss, black, navy]);
  good('puffer', 'Down jacket', 'coat', 'puffer', 220, 'puffer', 's', [black, orange, moss, blue]);
  good('longpuffer', 'Long down coat', 'coat', 'longpuffer', 340, 'puffer', 's', [black, cream, moss]);
  good('fleece', 'Fleece jacket', 'coat', 'fleece', 95, 'jacket', 's', [['Cream and teal', 0xe9dfc9, 0x1f5a5c], ['Gray and orange', 0x8c8d8e, 0xd0632a]]);
  good('shell', 'Rain jacket', 'coat', 'raincoat', 160, 'jacket', 's', [['Yellow', 0xd3a531], teal, black]);
  good('anorak', 'Anorak', 'coat', 'anorak', 170, 'jacket', 's', [['Rust and navy', 0x9a4a2c, 0x1f2a40], ['Teal and sand', 0x1f5a5c, 0xcdb899], ['Black and lime', 0x17181b, 0xb7cc3a]]);
  good('leather', 'Leather jacket', 'coat', 'leather', 390, 'jacket', 'bs', [black, brown]);
  good('jeans', 'Straight jeans', 'legs', 'jeans', 95, 'jeans', 's', [indigo, faded, black]);
  good('slim', 'Slim jeans', 'legs', 'slim', 95, 'jeans', 's', [indigo, black, faded]);
  good('widejeans', 'Wide jeans', 'legs', 'wide', 105, 'jeans', 's', [faded, indigo, cream]);
  good('joggers', 'Joggers', 'legs', 'joggers', 65, 'joggers', 's', [gray, black, navy]);
  good('cargo', 'Cargo pants', 'legs', 'cargo', 85, 'joggers', 's', [moss, black, sand]);
  good('leggings', 'Running tights', 'legs', 'leggings', 60, 'joggers', 's', [black, navy, wine]);
  good('court', 'Court sneakers', 'shoes', 'sneakers', 95, 'sneakers', 's', [['White and green', 0xf4f2ec, 0x2f5a44], ['White and navy', 0xf4f2ec, 0x1f2a40], ['Black and white', 0x17181b, 0xf4f2ec], ['Pink and white', 0xe58fb0, 0xf4f2ec]]);
  good('high', 'High-tops', 'shoes', 'hightops', 110, 'hightops', 's', [['White and red', 0xf4f2ec, 0xa32a2c], ['Black and white', 0x17181b, 0xf4f2ec], ['Navy and gold', 0x1f2a40, 0xb98a32]]);
  good('runners', 'Running shoes', 'shoes', 'runners', 135, 'runners', 's', [['Gray and orange', 0x5d6672, 0xe06a3a], ['White and lime', 0xf4f2ec, 0xb7cc3a], ['Navy and pink', 0x1f2a40, 0xe58fb0]]);
  good('skate', 'Skate shoes', 'shoes', 'skate', 75, 'skate', 's', [['Navy', 0x1f2a40, 0x17181b], ['Rust', 0x9a4a2c, 0x17181b], ['Black', 0x17181b, 0x17181b]]);
  good('hikers', 'Hiking boots', 'shoes', 'hikers', 180, 'hikers', 's', [['Brown', 0x6b5640, 0x3c4650], ['Moss', 0x5d6b4a, 0x2f343a], ['Gray', 0x6a6d70, 0xa32a2c]]);
  good('work', 'Work boots', 'shoes', 'boots', 170, 'boots', 's', [['Honey', 0x9a6a3a, 0x5b4630], ['Black', 0x17181b, 0x17181b]]);
  good('platform', 'Platform sneakers', 'shoes', 'platform', 140, 'platform', 's', [['White', 0xf4f2ec, 0xf4f2ec], ['Black', 0x17181b, 0x17181b], ['Cream and pink', 0xe9dfc9, 0xe58fb0]]);
  good('pack', 'Backpack', 'bag', 'backpack', 90, 'backpack', 's', [black, navy, moss, rust]);
  good('sling', 'Sling bag', 'bag', 'sling', 55, 'sling', 's', [black, moss, teal]);
  good('cap', 'Baseball cap', 'hat', 'cap', 32, 'hat_cap', 's', [navy, black, pine, cream]);
  good('beanie', 'Beanie', 'hat', 'beanie', 28, 'hat_beanie', 's', [black, rust, gray, cream]);
  good('bucket', 'Bucket hat', 'hat', 'bucket', 38, 'hat_bucket', 's', [black, sand, moss]);

  // More of the colors they come in: whole stores are known by them. (Only ever added at the end: what somebody bought is kept by its number)
  const also = (ids, ...cols) => { for (const id of ids.split(' ')) { const g = BYID.get(id); if (g) for (const c of cols) if (g.cols.length < 12 && !g.cols.some(q => q[1] === c[1])) g.cols.push(c); } };
  also('tee longtee', cream, rose, red, sky, coal, yellow); also('tank crop', rose, lilac, sky, coal, mint); also('leggings', lilac, moss, plum, coal, teal, rose); also('joggers', stone, moss, cream, coal, sky); also('hoodie', white, lilac, sky, sand, red, pine); also('zip', stone, sky, white, moss); also('polo', sky, white, black, coal, red, orange, teal, pink, yellow); also('merino', black, coal, stone, sky, rose); also('poplin', cream, pink, blue, black); also('blouse', white, sky, sand, navy); also('chinos', black, olive, coal, gray); also('suit', brown, stone, blue, cream); also('blazer', gray, brown, blue, cream, stone); also('overcoat', gray, black, brown); also('daydress', cream, sky, rose, sand, red, yellow, lilac); also('slip', black, sky, cream, gold); also('wrap', red, sand, sky, cream); also('puffer', white, navy, red, stone, coal); also('pack', gray, teal, red, sand); also('tote', cream, navy, sand); also('handbag', brown, navy, sand, rose, red); also('cap', white, red, sand, moss); also('beanie', navy, moss, red, gold); also('bomber', sand, coal, wine); also('leather', wine, tan); also('longcoat', cream, brown, wine, stone);
  also('track', ['Pink and white', 0xe58fb0, 0xf4f2ec], ['Cream and black', 0xe9dfc9, 0x17181b], ['Lilac and white', 0xa99ac4, 0xf4f2ec], ['Gray and white', 0x8c8d8e, 0xf4f2ec], ['Royal blue and white', 0x2547a0, 0xf4f2ec], ['Teal and white', 0x1f5a5c, 0xf4f2ec]); also('jersey', ['Red and white', 0xa8262c, 0xf4f2ec], ['Royal blue and gold', 0x2547a0, 0xb98a32], ['Black and red', 0x17181b, 0xa8262c], ['Navy and lime', 0x1f2a40, 0xb7cc3a]); also('court', ['White', 0xf4f2ec, 0xf4f2ec], ['Red and white', 0xa8262c, 0xf4f2ec], ['Gray and white', 0x8c8d8e, 0xf4f2ec], ['Navy and white', 0x1f2a40, 0xf4f2ec]); also('runners', ['Black and white', 0x17181b, 0xf4f2ec], ['Royal blue and orange', 0x2547a0, 0xe06a3a], ['Pink and white', 0xe58fb0, 0xf4f2ec], ['White', 0xf4f2ec, 0xc3c5c6], ['Red and black', 0xa8262c, 0x17181b]); also('high', ['Royal blue and white', 0x2547a0, 0xf4f2ec], ['Red and black', 0xa8262c, 0x17181b], ['White', 0xf4f2ec, 0xf4f2ec]); also('skate', ['White', 0xf4f2ec, 0xf4f2ec], ['Checked red', 0xa8262c, 0xf4f2ec], ['Moss', 0x5d6b4a, 0xf4f2ec]);
  good('sandals', 'Leather sandals', 'shoes', 'sandals', 110, 'sandals', 'bs', [['Brown', 0x5b3d2a, 0x2a1c14], ['Tan', 0xa06b43, 0x3a2a20], ['Black', 0x17181b, 0x17181b], ['Cream', 0xe9dfc9, 0x3a2a20]]); good('slides', 'Slides', 'shoes', 'slides', 40, 'slides', 's', [['Black', 0x17181b, 0x17181b], ['White', 0xf4f2ec, 0xf4f2ec], ['Navy', 0x1f2a40, 0xf4f2ec]]);
  good('chain', 'Fine chain', 'neck', 'chain', 180, 'chain', 'b', [['Gold', 0xd4a24a], ['Silver', 0xc9ccd0], ['Rose gold', 0xd9a088]]); good('pendant', 'Pendant necklace', 'neck', 'pendant', 260, 'pendant', 'b', [['Gold', 0xd4a24a], ['Silver', 0xc9ccd0], ['Rose gold', 0xd9a088]]); good('bowtie', 'Bow tie', 'neck', 'bowtie', 60, 'bowtie', 'b', [black, navy, wine]); good('bandana', 'Cotton bandana', 'neck', 'bandana', 18, 'bandana', 's', [red, navy, black, cream]);
  // glasses: the frame, and the lenses if they are dark
  { const FR = [['Black', 0x141416], ['Tortoise', 0x4a2a16], ['Honey', 0x9a6a3a], ['Clear', 0xd8d4cc], ['Navy', 0x1f2a40], ['Wine', 0x5e2230]], ME = [['Gold', 0xc9a25a], ['Silver', 0xb9bcc0], ['Black', 0x141416], ['Rose gold', 0xd0a08a]], dark = L => L.map(c => [c[0], c[1], undefined, { lensC: c[1] === 0x141416 ? 0x0e1013 : 0x2a170c }]);
    for (const [n, name, metal] of [['round', 'Round', 1], ['square', 'Square', 0], ['rect', 'Rectangular', 0], ['aviator', 'Aviator', 1], ['cat', 'Cat eye', 0], ['oval', 'Oval', 0], ['half', 'Browline', 0], ['big', 'Oversized', 0], ['sport', 'Wraparound', 0]]) { const L = metal ? ME : FR; if (n !== 'sport') good('specs' + n, name + ' glasses', 'glasses', n, 145, 'glasses_' + n, 'b', L, { lensC: -1 }); good('sun' + n, n === 'sport' ? 'Sport sunglasses' : name + ' sunglasses', 'glasses', n, 165, 'sun_' + n, 'b', dark(L)); }
    const JW = [['Gold', 0xd4a24a], ['Silver', 0xc9ccd0], ['Rose gold', 0xd9a088]]; for (const [n, name, price] of [['stud', 'Ball studs', 90], ['gem', 'Diamond studs', 650], ['pearl', 'Pearl earrings', 220], ['hoop', 'Small hoops', 140], ['hoops', 'Large hoops', 190], ['drop', 'Drop earrings', 240]]) good('ear' + n, name, 'earring', n, price, 'ear_' + n, 'b', JW);
    good('watchclassic', 'Dress watch', 'watch', 'classic', 320, 'watch_classic', 'b', [['Brown', 0x4a2c1a], ['Black', 0x17181b], ['Tan', 0xa06b43], ['Navy', 0x1f2a40]]); good('watchdiver', 'Diving watch', 'watch', 'diver', 540, 'watch_diver', 'b', [['Steel', 0xb4b8bd], ['Black', 0x17181b], ['Gold', 0xc9a25a]]); good('watchdigital', 'Digital watch', 'watch', 'digital', 60, 'watch_digital', 's', [black, moss, white, red]); good('watchsmart', 'Smart watch', 'watch', 'smart', 299, 'watch_smart', 'bs', [black, white, navy, pink]);
    good('phonesover', 'Headphones', 'phones', 'over', 249, 'phones_over', 's', [black, white, navy, sand]); good('phonesbuds', 'Earbuds', 'phones', 'buds', 129, 'phones_buds', 's', [white, black]);
  }

  const tone = q => q.g.cols[q.c] || q.g.cols[0], color = q => { const c = tone(q), k = q.g.key + 'C', o = Object.assign({ [q.g.key]: q.g.item }, q.g.set, c[3]); if (AVATAR.BY[k]) o[k] = c[1]; if (c[2] !== undefined && AVATAR.BY[C2[k]]) o[C2[k]] = c[2]; return o; };      // what putting it on changes in a character
  const same = (a, b) => a.g === b.g && a.c === b.c, hex = v => '#' + v.toString(16).padStart(6, '0'), low = s => /^[A-Z]([A-Z]|-)/.test(s) ? s : s.charAt(0).toLowerCase() + s.slice(1), SHOWN = { top: 'chest', coat: 'chest', legs: 'legs', shoes: 'feet', bag: 'body', hat: 'hair', neck: 'chest', glasses: 'face', earring: 'face', phones: 'face', watch: 'hands' }, DONNED = /^(shoes|bag|hat|neck|glasses|earring|phones|watch)$/;      // (DONNED: what needs no fitting room)
  // something that is not worn: only a name, a price, and a thing of the library that stands for it
  const PLAIN = new Map(), plain = (prop, tint, name, price) => { const k = prop + tint + name + price; let g = PLAIN.get(k); if (!g) PLAIN.set(k, g = { id: '', name, key: 'thing', price: price || 0, hang: prop, at: '', cols: [['', tint ? parseInt(tint.slice(1), 16) : -1]], set: {}, plain: true, free: !price }); return g; };
  const worn = q => { const o = color(q), m = AVATAR.me; for (const k in o) if (m[k] !== o[k]) return false; return true; }, long = q => q.g.key === 'top' && /dress|slip/.test(q.g.hang);

  // ----------------------------------------------------------------------------- what the player has
  const mine = () => STORE.d.wares || (STORE.d.wares = []), owned = () => mine().map(w => ({ g: BYID.get(w[0]), c: w[1] })).filter(q => q.g).reverse(), have = q => !q.g.plain && mine().some(w => w[0] === q.g.id && w[1] === q.c);
  function clean(j) { const out = []; if (Array.isArray(j)) for (const w of j.slice(0, 400)) if (Array.isArray(w) && typeof w[0] === 'string' && /^[a-z]{2,16}$/.test(w[0]) && Number.isInteger(w[1]) && w[1] >= 0 && w[1] < 12 && !out.some(o => o[0] === w[0] && o[1] === w[1])) out.push([w[0], w[1]]); return out; }      // a saved list, whatever is in it (a piece this game does not know is kept: another one may)
  const own = q => { if (!q.g.plain && !have(q)) { mine().push([q.g.id, q.c]); STORE.save(); for (const f of AVATAR.hooks) f(AVATAR.me); } };
  const has = (key, id) => { const it = (AVATAR.ITEMS[key] || {})[id]; return !it || !it.shop || mine().some(w => { const g = BYID.get(w[0]); return g && g.key === key && g.item === id; }); };
  const where = (key, id) => { const g = GOODS.find(g => g.key === key && g.item === id); return !g ? '' : /^(glasses|earring|watch|phones)$/.test(key) || /chain|pendant/.test(id) ? 'In the mall' : g.at === 's' ? 'In the sneaker and sport stores' : g.at === 'bs' ? 'In any clothes store' : 'In the finer clothes stores'; };
  const free = () => !isFinite(CITY.cash()), cost = n => free() ? 'On the house' : CITY.money(n), owe = L => L.reduce((s, q) => s + (have(q) ? 0 : q.g.price), 0);
  function pay(list) { const L = list.filter(q => !have(q)); if (!L.length) return true; if (!CITY.spend(owe(L), L.length > 1 ? L.length + (L.some(q => q.g.plain) ? ' things' : ' pieces of clothing') : L[0].g.name)) return false; for (const q of L) own(q); till(); return true; }

  // ----------------------------------------------------------------------------- what is heard: hangers on a rail, cloth, a curtain, the till
  const noise = (type, f, q, g0, dur, at = 0) => { if (!AUD.on || !AUD.nb) return; try { const c = AUD.ctx, t = c.currentTime + at, s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = AUD.nb; b.type = type; b.frequency.value = f; b.Q.value = q; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(g0, t + Math.min(0.02, dur * 0.3)); g.gain.exponentialRampToValueAtTime(0.0008, t + dur); s.connect(b); b.connect(g); g.connect(AUD.master); s.start(t, Math.random() * 1.6); s.stop(t + dur + 0.02); } catch (e) { } };
  const ping = (f, g0, dur, at = 0) => { if (!AUD.on) return; try { const c = AUD.ctx, t = c.currentTime + at, o = c.createOscillator(), g = c.createGain(); o.frequency.value = f; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(g0, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0006, t + dur); o.connect(g); g.connect(AUD.master); o.start(t); o.stop(t + dur + 0.02); } catch (e) { } };
  const hanger = () => { noise('bandpass', 3100, 6, 0.10, 0.07); ping(2350, 0.018, 0.09, 0.03); noise('bandpass', 2300, 0.8, 0.05, 0.22, 0.04); }, rustle = (k = 1) => noise('bandpass', 2600, 0.7, 0.055 * k, 0.24), curtain = () => { for (let i = 0; i < 9; i++) noise('bandpass', 3400 + i * 90, 5, 0.05, 0.05, i * 0.055 + Math.random() * 0.02); noise('bandpass', 900, 0.6, 0.10, 0.6); }, till = () => { ping(1568, 0.05, 0.16); ping(2093, 0.05, 0.30, 0.09); };

  // ----------------------------------------------------------------------------- a store: what is where in it
  const SITES = new Map(); let site = null, on = '', hello = 0; const arm = [], MOST = 6;      // arm: what the player has taken along: [{ g, c }, ...]
  // What a store is known for (stock: a word on the place or in its look). In such a store other garments hang in the places of those that the room was arranged with: kind -> kind; what is not named stays. fond: what it has more of than of anything else
  const STOCK = {
    women: { swap: { shirt: 'blouse', stripe: 'dress', trousers: 'skirt' }, fond: /slip|wrap|midi|blouse|palazzo|heels|flats|handbag|daydress/ },
    men: { swap: { blouse: 'shirt', slip: 'blazer', dress: 'trousers', skirt: 'trousers', cable: 'knit' }, fond: /poplin|stripe|suit|chinos|overcoat|peacoat|loafers|oxfords|merino|flatcap|tie/ },
    suits: { swap: { blouse: 'shirt', slip: 'blazer', dress: 'blazer', skirt: 'trousers', knit: 'shirt', cable: 'roll' }, fond: /suit|tux|blazer|poplin|stripe|overcoat|oxfords|tie/ },
    evening: { swap: { shirt: 'dress', stripe: 'slip', knit: 'slip', cable: 'dress', roll: 'blouse', trousers: 'skirt' }, fond: /slip|wrap|tux|heels|handbag|midi/ },
    bridal: { swap: { shirt: 'slip', stripe: 'dress', blouse: 'dress', knit: 'slip', cable: 'dress', roll: 'slip', trousers: 'skirt', coat: 'dress', blazer: 'slip' }, fond: /slip|wrap|daydress|heels|midi/, pale: true },
    vintage: { swap: { slip: 'flannel', blouse: 'shirt' }, fond: /teddy|leather|denim|flannel|cable|trench|fedora|beret|chunky/ },
    basics: { swap: { slip: 'tee', blouse: 'tee', stripe: 'tee', cable: 'hoodie', skirt: 'jeans', blazer: 'hoodie' }, fond: /tee|polo|chinos|merino|jeans/ },
    denim: { swap: { hoodie: 'jeans', tee: 'jeans', puffer: 'trucker', shirt: 'jeans', blouse: 'jeans', dress: 'trucker', jacket: 'trucker', slip: 'jeans', trousers: 'jeans', skirt: 'jeans' }, fond: /denim|jeans|slim|widejeans|tee|flannel/ },
    outdoor: { swap: { tee: 'flannel', shirt: 'flannel', blouse: 'jacket', dress: 'puffer', slip: 'jacket', skirt: 'joggers', coat: 'puffer', blazer: 'jacket' }, fond: /shell|anorak|puffer|longpuffer|fleece|hikers|work|pack|beanie|bucket|cargo/ },
    sport: { swap: { flannel: 'tee', puffer: 'jacket', shirt: 'tee', blouse: 'tee', dress: 'joggers', slip: 'tee', trousers: 'joggers', skirt: 'joggers', coat: 'jacket', blazer: 'hoodie' }, fond: /track|tank|leggings|runners|joggers|jersey|zip|longtee/ }
  }, wordOf = p => { const R = p.room, w = p.stock || R && R.look && R.look.stock || ''; return STOCK[w] ? w : ''; };
  // the same as INTERIOR wants it in a look: { hung_shirt_side: 'hung_blouse_side', ... } (87_inside.js, as a room is opened)
  const swaps = w => { const o = {}, S = STOCK[w]; if (S) for (const k in S.swap) for (const e of ['', '_side']) o['hung_' + k + e] = 'hung_' + S.swap[k] + e; return o; };
  // Every piece hangs there in a color (its place in `holds`), so that a rail goes well together. A store has of each piece the color it sells that comes closest; and which of the strong colors are where differs from store to store
  const FAMILY = [[0xc2a27c, 0xa97f58, 0x7b553b, 0x93533a], [0xc3ced6, 0x8fa3b3, 0x4f6579, 0x222c3a], [0xc3c3aa, 0x8b936f, 0x5a6547, 0x2a3428], [0xdcbab2, 0xb36b66, 0x6d2a35, 0x3a1820]], RGB = v => [v >> 16 & 255, v >> 8 & 255, v & 255], apart = (a, b) => { const p = RGB(a), q = RGB(b), l = (p[0] * 0.3 + p[1] * 0.59 + p[2] * 0.11) - (q[0] * 0.3 + q[1] * 0.59 + q[2] * 0.11); return (Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) + Math.abs(l)) / 255; };
  const mix = (a, b, k) => { const p = RGB(a), q = RGB(b); return p.reduce((s, v, i) => s << 8 | Math.round(v + (q[i] - v) * k), 0); };
  const choice = (W, home, r) => { const used = new Map(), had = k => used.get(k) || 0; return (kind, want) => {      // of all pieces that hang like this the one whose color comes closest, and not always the same one
    let L = kind[0] === '#' ? [BYID.get(kind.slice(1))].filter(Boolean) : GOODS.filter(g => g.hang === kind || g.also === kind); if (home && L.some(g => g.at.includes(home))) L = L.filter(g => g.at.includes(home)); let best = null, bd = 1e9; for (const g of L) g.cols.forEach((q, c) => { const d = (want === undefined ? 0 : apart(want, q[1])) + 0.10 * had(g.id) + 0.30 * had(g.id + c) - (W && W.fond.test(g.id) ? 0.20 : 0) + 0.12 * r(); if (d < bd) { bd = d; best = { g, c }; } });
    if (best) { used.set(best.g.id, had(best.g.id) + 1); used.set(best.g.id + best.c, had(best.g.id + best.c) + 1); } return best;
  }; };
  // the same for the stores the page fills (87_stocked.js): kind and color -> { id, hex }; and the color a piece is sold in that comes closest to one
  const picker = (word, at, r) => { const f = choice(STOCK[word], at, r); return (kind, c) => { const q = f(kind, parseInt(c.slice(1), 16)); return q ? { id: q.g.id, hex: hex(tone(q)[1]) } : null; }; }, tint = (id, c) => { const g = BYID.get(id), v = parseInt(c.slice(1), 16); return g ? hex(g.cols.reduce((a, b) => apart(b[1], v) < apart(a[1], v) ? b : a)[1]) : c; };
  function* fill(p, S) {           // as it opens: which pieces it has, on which rack, in which colors, one rack a picture (it may open while the player is still in the car). (On a rail several copies of the same piece hang side by side: its sizes)
    const r = mulberry(Math.floor(hashStr('wares ' + p.id) * 4294967296)), W = STOCK[wordOf(p)], other = W && !/^[xm]_/.test(p.kind) ? k => W.swap[k] || k : k => k, turn = [0, 1, 2, 3].map(v => [r(), v]).sort((a, b) => a[0] - b[0]).map(q => q[1]);
    const moved = v => { for (let f = 0; f < 4; f++) { const i = FAMILY[f].indexOf(v); if (i >= 0) return FAMILY[turn[f]][i]; } return v; };
    const pick = choice(W, p.kind === 'street' || p.kind === 'x_levis' ? 's' : 'b', r), known = p.kind === 'street' ? ['tee', 'hoodie', 'jacket', 'jeans', 'flannel'] : p.kind === 'boutique' ? ['shirt', 'knit', 'coat', 'trousers', 'dress'] : [];
    for (const m of p.marks('rack')) {
      const R = { m, doll: m.sort === 'mannequin', list: [] }; (m.holds || known).map(h => Array.isArray(h) ? h : [h]).forEach(([kind, x = m.x, y = m.y, z = m.z, tint, name, price], k) => {
        const own = kind[0] === '#' && tint && BYID.get(kind.slice(1)), sure = own ? own.cols.findIndex(c => hex(c[1]) === tint) : -1; kind = kind[0] === '#' || name ? kind : other(kind); const v = tint ? moved(parseInt(tint.slice(1), 16)) : undefined, q = name ? { g: plain(kind, tint, name, price), c: 0 } : sure >= 0 ? { g: own, c: sure } : pick(kind, v !== undefined && W && W.pale ? mix(v, 0xf4efe6, 0.75) : v); if (!q) return; Object.assign(q, { x, y, z, kind, k, copies: [] }); if (p.room.copy) for (let n = 0; n < 12; n++) { const c = p.room.copy(m.id + '_' + k + '_' + n); if (!c) break; if (!name && sure < 0) c.tint(hex(tone(q)[1])); q.copies.push(c); } R.list.push(q); });
      if (R.list.length) S.racks.push(R); yield;
    }
  }
  const stock = p => { const S = { p, racks: [], fits: p.marks('fit'), till: p.marks('order')[0] || null, asked: new Set(), go: null }; S.go = fill(p, S); return S; }, stocked = (S, all) => { do if (S.go.next().done) S.go = null; while (S.go && all); };
  // What one takes in hand is a finer one of its kind. It is fetched as somebody comes up to the rack (true: it is there)
  const nameOf = q => (q.g.plain ? '' : HUNG.test(q.g.hang) ? 'hung_' : 'ware_') + q.g.hang;
  function want(name) {
    const S = site, room = S && S.p.room, K = room && room.pack, k = 'prop_' + name; if (!room || !room.prop) return false; if (!K || !K.with || !room.things || K.with[k] || K.made && K.made[name]) return true;
    if (!S.asked.has(k) && PACKS.has(k)) { S.asked.add(k); PACKS.get(k).then(p => { if (K.with[k]) { S.asked.delete(k); PACKS.drop(k); } else K.with[k] = p; room.things.delete(name); const s = room.sets.get(name); if (s && !s.T) room.sets.delete(name); }).catch(() => { }); } return false;
  }
  INSIDE.on('open', p => { if (p.marks('rack').length) SITES.set(p.id, stock(p)); });      // (whatever room it is: one with racks is a store)
  INSIDE.on('close', p => { const S = SITES.get(p.id); if (S) for (const k of S.asked) PACKS.drop(k); SITES.delete(p.id); }); INSIDE.on('enter', p => { site = SITES.get(p.id) || null; if (site && site.go) stocked(site, true); arm.length = 0; hello = site ? 2.2 : 0; if (p.bare && !p.hall) carry(false); else load(); });      // (home: the bag is put down. The hall of the mall is no home, it goes along from store to store)
  INSIDE.on('leave', () => { if (on) stop(); if (arm.length) { toast('What you had on your arm stays in the store', '#39424e', 3); arm.length = 0; } site = null; load(); });

  // where the player stands, seen from a mark: [how far out from it, how far to the side]; a spot of the room as a place in the scene
  const D = d => [Math.sin(d * D2R), Math.cos(d * D2R)], me = () => site.p.toRoom(P.x, P.z), from = m => { const [x, y] = me(), [a, b] = D(m.h), dx = x - m.x, dy = y - m.y; return [-(dx * a + dy * b), dx * b - dy * a]; }, spot = (x, y, z) => { const q = site.p.toWorld(x, y, z); return new THREE.Vector3(-q[0], q[2], q[1]); };
  function nearest() {             // the rack somebody stands at
    let best = null, bd = 9; for (const R of site.racks) {
      const w = Math.max(0.3, (R.m.w || 1) / 2); let d; if (R.doll || R.m.sort === 'table') { const [x, y] = me(), a = R.m.mid || R.m.at || [R.m.x, R.m.y]; d = Math.hypot(x - a[0], y - a[1]) - (R.doll ? 0.2 : w); if (d > 0.95) continue; } else { const [o, side] = from(R.m), out = R.m.both ? Math.abs(o) : o, more = Math.max(0, Math.abs(side) - w); d = Math.abs(out - 0.3) + more; if (out < -0.25 || out > 1.35 || more > 0.25) continue; } if (d < bd) { bd = d; best = R; }
    } return best;
  }
  // whether the till is in reach: from before it, and with something on the arm from any side as near as that (a shelf may stand right beside it, and then the till comes first)
  const paying = () => { const m = site.till; if (!m) return false; const [out, side] = from(m), [x, y] = me(); return out > -0.6 && out < 0.9 && Math.abs(side) < 1.1 || !!(arm.length && m.at) && Math.hypot(x - m.at[0], y - m.at[1]) < 1.35; };
  const NAMES = { shirt: 'shirts', stripe: 'shirts', flannel: 'shirts', blouse: 'blouses', knit: 'knitwear', cable: 'knitwear', roll: 'knitwear', dress: 'dresses', slip: 'dresses', coat: 'coats', blazer: 'jackets', trousers: 'pants', skirt: 'skirts', tee: 'T-shirts', hoodie: 'hoodies', jacket: 'jackets', trucker: 'denim jackets', puffer: 'down jackets', jeans: 'jeans', joggers: 'sweatpants', scarf: 'scarves', tie: 'ties', polo: 'polo shirts', cargo: 'pants', leggings: 'tights', chain: 'necklaces', pendant: 'necklaces' }, BYKEY = { shoes: 'shoes', bag: 'bags', hat: 'hats', glasses: 'glasses', earring: 'earrings', watch: 'watches', phones: 'headphones' };
  const kinds = R => { const L = [...new Set(R.list.map(q => NAMES[q.kind] || NAMES[q.g.hang] || BYKEY[q.g.key] || 'accessories'))]; return L.length > 3 ? 'clothes' : L.length > 1 ? L.slice(0, -1).join(', ') + ' and ' + L[L.length - 1] : L[0]; };
  const words = R => R.doll ? 'See what the mannequin is wearing' : R.list.every(q => q.g.plain) ? { table: 'See what is on the table', case: 'See what is in the case' }[R.m.sort] || 'See what is on the shelf' : 'Look through the ' + kinds(R), clothes = () => arm.filter(q => !q.g.plain);
  FOOT.offer(() => {
    if (!site || on || dressing || !AFOOT) return null; const [x, y] = me(), f = site.fits.find(m => Math.hypot(x - m.x, y - m.y) < 1.75);
    const C = f && clothes(); if (f) return C.length ? { key: 'E', text: 'Try on ' + (C.length > 1 ? 'the ' + C.length + ' pieces on your arm' : 'the ' + low(C[0].g.name)), go: () => fit(f) } : { key: 'E', text: 'Take something along to try it on', no: true };
    if (arm.length && paying()) { const n = arm.filter(q => !have(q)).length; return { key: 'E', text: (free() ? 'Take home ' : 'Buy ') + (n > 1 ? 'the ' + n + (clothes().length === n ? ' pieces' : ' things') : 'the ' + low((arm.find(q => !have(q)) || arm[0]).g.name)) + ' · ' + cost(owe(arm)), go: () => { if (pay(arm)) { say('Thank you. Enjoy!'); bagged(arm.splice(0), true); } } }; }
    const R = nearest(); if (R) for (const q of R.list) want(nameOf(q)); if (R) return { key: 'E', text: words(R), go: () => look(R) };
    return !arm.length && paying() ? { key: 'E', text: 'Pick something out first, then ' + (free() ? 'bring it here' : 'pay for it here'), no: true } : null;      // (or E would open the list of restaurants)
  });
  function say(t) { const c = GUESTS && GUESTS.staff ? GUESTS.staff('clerk') : null; if (c && c.say) c.say(t); }
  // what is bought at the till is carried out in a paper bag, until they get into a car, a train or home
  // on the bag stands the name of the store, as it is on its sign: the same letters, the same colors. (Two whose rooms are copies of the real ones bring their signs along: 37_likeness.js knows of none)
  const SIGN = { x_levis: { text: 'Levi’s', face: 'inter', color: 0xf6f4ef, board: 0x8e1b22 }, x_freepeople: { text: 'free people', face: 'caveat', color: 0x8a6f35, board: 0xf3f0e8 } };
  function named() {
    const p = site && site.p, like = p && typeof LIKENESS !== 'undefined' && LIKENESS.of(p) || {}, s = (like.front || {}).sign || p && SIGN[p.kind] || {}, num = c => typeof c === 'number' ? c : c ? parseInt(String(c).slice(1), 16) : -1, l = c => { const q = RGB(c); return (q[0] * 0.3 + q[1] * 0.59 + q[2] * 0.11) / 255; }; if (!p) return Promise.resolve();
    const face = s.face || 'josefinB', text = s.text ? s.up ? s.text.toUpperCase() : s.text : p.name, paper = num(s.board) >= 0 ? num(s.board) : 0xefe8da; let color = num(s.color) >= 0 ? num(s.color) : 0x2b2622; if (Math.abs(l(color) - l(paper)) < 0.28) color = l(paper) > 0.5 ? 0x2b2622 : 0xf4f0e6;
    return PRINT.load(face).catch(() => { }).then(() => { AVATAR.BAG = { text, font: px => PRINT.letters(face, px), color, paper, id: Math.floor(hashStr(text) * 0xffffff) }; });
  }
  let bagOf = false, below = false, k0 = 0; const carry = yes => { const go = () => { bagOf = !!yes; load(); }; if (yes) named().then(go, go); else go(); }, load = () => { const C = clothes(), w = C.length && site && !/fit|try/.test(on) && AVATAR.ITEMS.bag.armful ? { bag: 'armful', bagC: tone(C[C.length - 1])[1] } : bagOf && !below && AVATAR.ITEMS.bag.shopbag ? { bag: 'shopbag', bagC: AVATAR.BAG ? AVATAR.BAG.id : 0 } : null, was = FOOT.ME.with; if (JSON.stringify(was || null) === JSON.stringify(w)) return; FOOT.ME.with = w; if (w && w.bag === 'armful') FOOT.hands = hands; for (const f of AVATAR.hooks) f(AVATAR.me); };
  // the left arm is bent while something lies over it
  const HOLDS = [[7, -0.12], [10, 0.16], [11, 1.42], [25, 0.10], [29, -0.16]], hands = (fig, dt) => { const yes = !!FOOT.ME.with && FOOT.ME.with.bag === 'armful'; k0 = clamp(k0 + (yes ? 1 : -1) * dt / 0.35, 0, 1); const e = k0 * k0 * (3 - 2 * k0); for (const [i, v] of HOLDS) fig.v[i] += (v - fig.v[i]) * e; if (!yes && k0 <= 0 && FOOT.hands === hands) FOOT.hands = null; };
  const down = yes => { if (below !== !!yes) { below = !!yes; load(); } };      // (whoever sits at a table has it standing under it: 87_dine.js)
  const bagged = (L, bag) => { const worn = L.some(q => !q.g.plain); toast(L.length > 1 ? 'They are yours' + (worn ? '. You find them in your wardrobe' : '') : 'It is yours' + (worn ? '. You find it in your wardrobe' : ''), '#2c5a3a', 3.2); if (bag) carry(true); };

  // ----------------------------------------------------------------------------- the camera, while it is ours: it glides from where it was
  const eye = { p: new THREE.Vector3(), l: new THREE.Vector3(), f: 50 }, cur = { p: new THREE.Vector3(), l: new THREE.Vector3(), f: 50 }, _v = new THREE.Vector3(); let held = false;
  function hold() { if (held) return; held = true; FOOT.hold(true); cur.p.copy(camera.position); cur.l.copy(camera.getWorldDirection(_v)).multiplyScalar(1.6).add(camera.position); cur.f = camera.fov; }
  function letgo() { if (!held) return; held = false; FOOT.fig.show(true); FX.glide(0.7); FOOT.hold(false); }
  const aim = (p, l, f) => { eye.p.copy(p); eye.l.copy(l); eye.f = f; };

  // ----------------------------------------------------------------------------- looking through a rack
  // What is looked at is a copy of its own of the garment (the fine one, 'hung_shirt'), taken from its place on the rail to where the player holds it up. It swings a little on its hook
  const hand = { q: null, c: null, t: 0, sw: 0, v: 0, a: 0, box: null }, HOLD = { rail: [0.62, 1.74], shelf: [0.45, 1.62], case: [0.40, 1.62], table: [0.25, 1.74], shoes: [0.45, 1.25], mannequin: [0.55, 1.74] }, HUNG = /^(trucker|knit|cable|roll|shirt|stripe|flannel|blouse|dress|slip|coat|blazer|trousers|skirt|tee|hoodie|jacket|puffer|jeans|joggers)$/; let rack = null, at = 0, born = null, way = 0, stale = false;      // (born: the key that began it does nothing else; way: which way the player looks at it, in degrees of the room)
  function look(R) { on = 'look'; if (GUESTS.aside) GUESTS.aside(R.m.id); born = window.event || null; rack = R; at = 0; const [x, y] = me(); let b = 1e9; R.list.forEach((q, i) => { const d = Math.hypot(q.x - x, q.y - y); if (d < b - 0.01) { b = d; at = i; } }); const a = R.m.mid || R.m.at || [R.m.x, R.m.y]; way = R.doll || R.m.sort === 'table' ? Math.atan2(a[0] - x, a[1] - y) / D2R : R.m.h + (R.m.both && from(R.m)[0] < 0 ? 180 : 0); hold(); show(); ui.open(true); }      // (at a table and at a mannequin from wherever they stand; both: a rail that stands free)
  function show() {                // the piece at hand: it comes out, the last one goes back
    const q = rack.list[at], R = site.p.room; back(); if (HUNG.test(q.g.hang)) hanger(); else rustle(0.6); Object.assign(hand, { q, c: null, t: 0, v: 1.6, sw: 0, a: 0, box: null }); ui.piece(q); place(0);
  }
  function grip() { const q = hand.q, c = want(nameOf(q)) ? site.p.room.prop(nameOf(q)) : null; if (!c) return; hand.c = c; const T = site.p.room.things && site.p.room.things.get(nameOf(q)); hand.box = T ? T.box : null; if (tone(q)[1] >= 0) c.tint(hex(tone(q)[1])); if (q.copies[0] && !rack.doll) q.copies[0].show(false); }
  function back() { const q = hand.q; if (!q) return; if (q.copies[0]) q.copies[0].show(true); if (hand.c) hand.c.free(); hand.c = hand.q = null; }
  function turnPiece(n) { const m = rack.list.length; if (!m) return; at = (at + n + m) % m; show(); }
  function turnColor(n) { const q = hand.q, m = q ? q.g.cols.length : 0; if (m < 2) return; q.c = (q.c + n + m) % m; const h = hex(tone(q)[1]); if (hand.c) hand.c.tint(h); for (const c of q.copies) c.tint(h); hand.v += 0.5; rustle(0.7); ui.piece(q); }
  function place(dt) {             // where it is just now, and where the camera is
    if (!hand.c) grip(); const q = hand.q, m = rack.m, [dx, dy] = D(way), [far, high] = HOLD[m.sort] || HOLD.rail; hand.t = Math.min(1, hand.t + dt / 0.42); const k = 1 - Math.pow(1 - hand.t, 3), hung = HUNG.test(q.g.hang), B = hand.box, mid = B ? (B.min.y + B.max.y) / 2 : 0.07, big = B ? Math.max(B.max.x - B.min.x, B.max.y - B.min.y, B.max.z - B.min.z) : 0.29, h1 = hung ? high : 1.38 - mid, x = q.x - dx * far * k, y = q.y - dy * far * k, z = lerp(hung && m.sort !== 'rail' ? h1 : q.z, h1, k), s = 0.16, turn = ((way % 360) + 360) % 360 > 180 ? way - 360 : way;      // (turn: from facing the street, as things hang on a rail, to facing the player)
    hand.v += (-hand.sw * 42 - hand.v * 2.6) * dt; hand.sw += hand.v * dt; if (hand.c) { hand.c.position.set(x, z, -y); hand.c.rotation.set(0, (hung ? 0 : 0.62 * k + (hand.a += k > 0.98 ? dt * 0.5 : 0)) - turn * k * D2R + hand.sw * 0.35, hung ? hand.sw * 0.05 : 0, 'YXZ'); }
    const off = hung ? 1.28 : clamp(big * 2.9 + 0.12, 0.34, 1.05), wide = hung ? 46 : clamp(2 * Math.atan(big / 0.84 / off) / D2R, 18, 48), t = hung ? s : Math.min(s, big * 0.55); aim(spot(q.x - dx * (far + off) + dy * t, q.y - dy * (far + off) - dx * t, hung ? 1.60 : 1.38 + Math.min(0.22, off * 0.24)), spot(q.x - dx * far + dy * t, q.y - dy * far - dx * t, hung ? h1 - 0.50 : 1.365), wide);
  }
  function take() { const q = hand.q; if (!q || q.g.free) return; const i = arm.findIndex(a => same(a, q)); if (i >= 0) arm.splice(i, 1); else if (arm.length >= MOST) { toast('Your arm is full. Try some of it on first', '#39424e', 2.4); return; } else arm.push({ g: q.g, c: q.c }); rustle(1.3); ui.piece(q); stale = true; }
  function buy() { const q = hand.q; if (!q || q.g.free || have(q)) return; if (pay([q])) { const i = arm.findIndex(a => same(a, q)); if (i >= 0) arm.splice(i, 1); stale = true; bagged([q], true); } ui.piece(q); }
  function stop() { back(); if (rack && GUESTS.aside) GUESTS.aside(null); if (dressing && /fit|try/.test(on)) dressing.close(); on = ''; rack = null; ui.open(false); letgo(); if (stale) { stale = false; load(); } }

  // ----------------------------------------------------------------------------- the fitting room: in, the curtain shut, and before the mirror
  const cabin = { m: null, k: 0, want: 0, part: null, there: false, was: null, turn: 0, see: 'body' };
  const go = (list, h, then) => { const L = list.map(q => site.p.toWorld(q[0], q[1])); if (FOOT.lead) { FOOT.lead(L.map(q => [q[0], q[1]]), { h: site.p.heading(h), v: 1.3, then }); return; } [P.x, P.z] = L[L.length - 1]; P.h = FOOT.ME.way = site.p.heading(h); then(); };
  function fit(m) {
    const [dx, dy] = D(m.h), L = clothes().map(q => ({ g: q.g, c: q.c })), out = [m.x - dx * 1.4, m.y - dy * 1.4]; on = 'fit'; load(); hold(); Object.assign(cabin, { m, k: 0, want: 0, there: false, turn: 0, see: 'body', part: m.curtain ? site.p.part(m.curtain) : null, was: Object.assign({}, AVATAR.me) }); if (cabin.part) cabin.part.traverse(q => { if (q.isMesh) q.material.side = THREE.DoubleSide; });      // (now it is seen from its other side as well: behind the player, in the mirror)
    const leave = () => { AVATAR.wear(cabin.was); STORE.d.me = AVATAR.me; cabin.was = null; STORE.save(); cabin.want = 0; cabin.there = false; curtain(); go([out], m.h + 180, () => { on = ''; letgo(); load(); }); };
    go([out, [m.x, m.y]], m.h, () => { cabin.want = 1; cabin.there = true; curtain(); wear(L[0]); dress({ from: L, title: 'Fitting room', see: p => { cabin.see = p; }, turn: a => { cabin.turn += a; }, done: leave }); });
  }
  const SEE = { body: [1.45, 0.92, 50], chest: [1.50, 1.22, 34], face: [1.62, 1.58, 22], hair: [1.62, 1.60, 24], legs: [1.30, 0.62, 38], feet: [1.10, 0.16, 28], hands: [1.40, 0.90, 32], back: [1.50, 1.18, 36] };      // for each part: how high the camera is, how high it looks, how wide it sees
  function before(dt) {            // the camera behind the player's shoulder, with them on one side and the mirror before both
    const m = cabin.m, [dx, dy] = D(m.h); cabin.k += clamp(cabin.want - cabin.k, -dt / 0.7, dt / 0.7); const e = cabin.k * cabin.k * (3 - 2 * cabin.k), c = cabin.part; if (c) c.scale.x = lerp(1, m.shut || 3.1, e);
    if (cabin.there) { const h = site.p.heading(m.h) + cabin.turn; P.h += Math.atan2(Math.sin(h - P.h), Math.cos(h - P.h)) * (1 - Math.exp(-dt * 8)); FOOT.ME.way = P.h; }
    const S = SEE[cabin.see] || SEE.body, tall = FOOT.fig.tall || 1, wall = (m.d || 1.9) / 2, s = 0.46, b = 0.78; aim(spot(m.x + dy * s - dx * b, m.y - dx * s - dy * b, S[0]), spot(m.x + dx * wall + dy * 0.27, m.y + dy * wall - dx * 0.27, lerp(S[0], S[1] * tall, 0.62)), S[2]);
  }

  // ----------------------------------------------------------------------------- shoes, bags, hats, glasses, earrings, watches: on they go, one after the other, before the nearest mirror, or where one stands. The camera is where the mirror is
  const trial = { h: 0, at: [0, 0], there: false, turn: 0, see: 'face' }, OFF = { glasses: 0.95, earring: 0.95, phones: 1.0, hat: 1.12, neck: 1.35, watch: 1.2 }, FRONT = { face: [0.76, 1.60, 1.565, 26], hair: [0.95, 1.64, 1.60, 30], chest: [1.18, 1.46, 1.30, 34], hands: [0.98, 1.26, 0.90, 32], feet: [1.30, 0.66, 0.09, 30], body: [2.2, 1.36, 0.94, 48], legs: [1.5, 0.95, 0.55, 40] };
  // whether the camera can be there: nothing of the furniture that is as high as it is
  const clearAt = (x, y, z) => !(site.p.room.solid || []).some(s => { if (!s.box) return false; const a = x - s.x, b = y - s.y, t = (180 - s.h) * D2R, c = Math.cos(t), n = Math.sin(t), u = a * c + b * n, v = b * c - a * n, [x0, y0, x1, y1, z1] = s.box; return u > x0 - 0.12 && u < x1 + 0.12 && v > y0 - 0.12 && v < y1 + 0.12 && z < (s.z || 0) + z1 + 0.1; }) && Math.abs(x) < site.p.room.w / 2 - 0.12 && y > -1.5 && y < site.p.room.d - 0.12;
  function tryOn() {
    const q0 = hand.q, L = []; if (!q0 || !DONNED.test(q0.g.key)) return; for (const q of rack.list) if (DONNED.test(q.g.key) && !L.some(a => same(a, q))) L.push({ g: q.g, c: q.c });
    const R = rack, [x, y] = me(), n = OFF[q0.g.key], F = site.fits, M = n ? site.p.marks('mirror').map(m => [Math.hypot(m.x - x, m.y - y) + (F.some(f => Math.hypot(f.x - m.x, f.y - m.y) < 1.4) ? 9 : 0), m]).filter(q => q[0] < 6).sort((a, b) => a[0] - b[0])[0] : null;
    back(); if (GUESTS.aside) GUESTS.aside(null); ui.open(false); on = 'try'; load(); if (M) { const m = M[1], [dx, dy] = D(m.h); Object.assign(trial, { at: [m.x + dx * n, m.y + dy * n], h: m.h + 180 }); } else { const [dx, dy] = D(way); Object.assign(trial, { at: [x - dx * 0.25, y - dy * 0.25], h: way + 180 }); }
    Object.assign(trial, { there: false, turn: q0.g.key === 'earring' ? 0.75 : q0.g.key === 'shoes' ? 0.35 : 0, see: SHOWN[q0.g.key] }); cabin.was = Object.assign({}, AVATAR.me);
    go([trial.at], trial.h, () => { trial.there = true; wear({ g: q0.g, c: q0.c }); dress({ from: L, title: 'In the mirror', see: p => { trial.see = p; }, turn: a => { trial.turn += a; }, done: () => { const last = L.findIndex(worn); if (cabin.was) { AVATAR.wear(cabin.was); STORE.d.me = AVATAR.me; STORE.save(); cabin.was = null; } trial.there = false; if (last >= 0) at = Math.max(0, R.list.findIndex(q => q.g === L[last].g)); on = 'look'; rack = R; load(); show(); ui.open(true); } }); });
  }
  function facing(dt) {
    const [d, up, see, f] = FRONT[trial.see] || FRONT.body, tall = FOOT.fig.tall || 1, [x, y] = trial.at, [dx, dy] = D(trial.h); if (trial.there) { const h = site.p.heading(trial.h) + trial.turn; P.h += Math.atan2(Math.sin(h - P.h), Math.cos(h - P.h)) * (1 - Math.exp(-dt * 8)); FOOT.ME.way = P.h; }
    let o = d; while (o > 0.8 && !clearAt(x + dx * o, y + dy * o, up)) o -= 0.12; aim(spot(x + dx * o + dy * 0.06, y + dy * o - dx * 0.06, up * tall), spot(x + dy * d * 0.13, y - dx * d * 0.13, see * tall), f * d / o);
  }

  // ----------------------------------------------------------------------------- what is on the screen while looking through a rack: its name, what it costs, its colors, the keys
  const mk = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt !== undefined) e.textContent = txt; if (tag === 'button') e.type = 'button'; return e; }, keyed = (k, t, fn, cls) => { const b = mk('button', cls); b.append(mk('kbd', '', k), document.createTextNode(t)); b.addEventListener('click', fn); return b; };
  const dots = (list, is, fn) => { const d = mk('div', 'cols'); d.setAttribute('role', 'group'); d.setAttribute('aria-label', 'Colors'); list.forEach((k, i) => { const b = mk('button', is(k, i) ? 'on' : ''); b.style.setProperty('--c', hex(k[1])); if (typeof k[2] === 'number') b.style.setProperty('--d', hex(k[2])); b.title = k[0]; b.setAttribute('aria-label', k[0]); b.setAttribute('aria-pressed', !!is(k, i)); b.addEventListener('click', () => fn(k, i)); d.append(b); }); return d; };
  const ui = (() => {
    const el = mk('div'); el.id = 'wares'; document.body.appendChild(el); return {
      open(yes) { el.classList.toggle('on', yes); document.body.classList.toggle('browsing', yes); },
      piece(q) {
        const got = have(q), taken = arm.some(a => same(a, q)), only = ((AVATAR.ITEMS[q.g.key] || {})[q.g.item] || {}).shop, tag = mk('div', 'tag'), keys = mk('div', 'keys'), n = rack.list.length; el.textContent = ''; el.append(tag, keys);
        tag.append(mk('h2', '', q.g.name), mk('p', '', (tone(q)[0] ? tone(q)[0] + ' · ' : '') + (got ? 'Yours' : q.g.free ? 'Not for sale' : cost(q.g.price)) + (only && !got ? ' · Only sold in stores' : '')), q.g.plain ? '' : dots(q.g.cols, (k, i) => i === q.c, (k, i) => turnColor(i - q.c)));
        if (n > 1) keys.append(keyed('A D', at + 1 + ' of ' + n, () => turnPiece(1))); if (q.g.cols.length > 1) keys.append(keyed('W S', 'Color', () => turnColor(1))); if (DONNED.test(q.g.key)) keys.append(keyed('Q', 'Try it on', tryOn)); if (!q.g.free) keys.append(keyed('E', taken ? 'Put it back' : arm.length ? 'Take it along (' + arm.length + ' on your arm)' : q.g.plain || DONNED.test(q.g.key) ? 'Take it along' : 'Take it along to try on', take)); if (!got && !q.g.free) keys.append(keyed('B', free() ? 'Take it home' : 'Buy it', buy)); keys.append(keyed('Esc', 'Done', stop));
      }
    };
  })();

  // ----------------------------------------------------------------------------- going through clothes before a mirror
  let dressing = null; const TITLES = { looks: 'Your looks', top: 'Tops', coat: 'Coats', legs: 'Bottoms', shoes: 'Shoes', bag: 'Bags', hat: 'Hats', neck: 'Neck', glasses: 'Glasses', earring: 'Earrings', watch: 'Watches', phones: 'Headphones' };
  const change = (o, k = 1) => { AVATAR.wear(o); STORE.d.me = cabin.was || AVATAR.me; rustle(k); };      // (what is only tried on is not kept: whoever closes the page in the fitting room comes back in their own clothes)
  function wear(q) { if (q) change(color(q), 1.2); }
  function wardrobe() {            // all that the player has, by kind: first what was bought, then what everybody has
    const out = { looks: [], top: [], coat: [], legs: [], shoes: [], bag: [], hat: [], neck: [], glasses: [], earring: [], watch: [], phones: [] }; for (const q of owned()) if (out[q.g.key]) out[q.g.key].push(q); (STORE.d.looks || []).forEach((c, i) => { if (c) out.looks.push({ look: c, name: c.name || 'Look ' + (i + 1) }); });
    for (const key in TITLES) { for (const it of Object.values(AVATAR.ITEMS[key] || {})) if (!it.hide && !it.shop) out[key].push({ item: it, key }); if (!out[key].length) delete out[key]; } return out;
  }
  function dress(o) {
    if (dressing) dressing.close(); born = window.event || null; const start = JSON.stringify(AVATAR.me), list = Array.isArray(o.from) ? o.from : null, all = list ? { all: list } : wardrobe(), tabs = Object.keys(all), el = mk('div'), nav = mk('nav'), ul = mk('ul'), more = mk('div', 'more'), foot = mk('footer'); let tab = list ? 'all' : 'top', sel = 0, turning = 0;
    el.id = 'dress'; el.append(mk('h2', '', o.title || 'Your clothes'), nav, ul, more, foot); nav.setAttribute('role', 'tablist'); nav.hidden = !!list; document.body.append(el); document.body.classList.add('dressing');
    const rows = () => all[tab] || [], keyOf = q => q.g ? q.g.key : q.key, isOn = q => q.g ? worn(q) : q.look ? Object.keys(q.look).every(k => k === 'name' || q.look[k] === AVATAR.me[k]) : AVATAR.me[q.key] === q.item.id, dye = q => q.key ? AVATAR.BY[q.key + 'C'] : null, see = q => { if (o.see) o.see(!q || q.look ? 'body' : long(q.g ? q : { g: {} }) ? 'body' : SHOWN[keyOf(q)] || 'body'); };
    const put = q => { if (q.g) wear(q); else change(q.look || { [q.key]: q.item.id }, 1.2); see(q); draw(); }, flags = () => { const q = rows()[sel]; return !q || q.look ? [] : AVATAR.FIELDS.filter(f => f.kind === 'flag' && !f.hide && (!f.when || f.when(AVATAR.me)) && (f.tab === 'top' && /top|coat/.test(keyOf(q)) || f.tab === keyOf(q) || f.group === 'Hat' && keyOf(q) === 'hat')); }, flip = f => { change({ [f.key]: !AVATAR.me[f.key] }); draw(); };
    function recolor(n) {          // the next color of what is chosen: those the store has it in, or any
      const q = rows()[sel]; if (!q || q.look) return; if (q.g) { const m = q.g.cols.length; if (!list || m < 2) return; q.c = (q.c + n + m) % m; put(q); return; } const f = dye(q), S = f && isOn(q) && f.swatches; if (!S) return; const i = S.findIndex(s => s[1] === AVATAR.me[f.key]); change({ [f.key]: S[(i + n + S.length) % S.length][1] }, 0.7); draw();
    }
    // what is bought in the fitting room is kept on if they are wearing it
    const got = L => { for (const q of L) { const i = arm.findIndex(a => a.g === q.g); if (i >= 0) arm.splice(i, 1); if (cabin.was && worn(q)) Object.assign(cabin.was, color(q)); } bagged(L); }, buyThem = L => { if (pay(L)) got(L); draw(); };
    function draw() {
      nav.textContent = ul.textContent = more.textContent = foot.textContent = ''; if (!list) for (const t of tabs) { const b = mk('button', '', TITLES[t]); b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', t === tab); b.addEventListener('click', () => goTab(t)); nav.append(b); }
      rows().forEach((q, i) => {
        const b = mk('button'), dot = mk('i'), li = mk('li', (i === sel ? 'sel' : '') + (isOn(q) ? ' worn' : '')), f = dye(q), c = q.g ? tone(q)[1] : q.look ? q.look.topC : isOn(q) && f ? AVATAR.me[f.key] : -1; dot.style.setProperty('--c', c >= 0 ? hex(c) : 'transparent'); if (q.g && typeof tone(q)[2] === 'number') dot.style.setProperty('--d', hex(tone(q)[2]));
        b.append(dot, mk('b', '', q.g ? q.g.name : q.look ? q.name : q.item.name), mk('span', '', q.g ? tone(q)[0] + (list ? ' · ' + (have(q) ? 'Yours' : cost(q.g.price)) : '') : isOn(q) ? 'On you' : '')); b.addEventListener('click', () => { sel = i; put(q); }); li.append(b); ul.append(li); if (i === sel && li.scrollIntoView) li.scrollIntoView({ block: 'nearest' });
      });
      const q = rows()[sel]; if (q) { const f = dye(q); if (q.g && list) more.append(dots(q.g.cols, (k, i) => i === q.c, (k, i) => { q.c = i; put(q); })); else if (f && f.swatches && isOn(q) && (!f.when || f.when(AVATAR.me))) more.append(dots(f.swatches, k => k[1] === AVATAR.me[f.key], k => { change({ [f.key]: k[1] }, 0.7); draw(); })); for (const g of flags()) { const b = mk('button', 'flag', g.name); b.setAttribute('aria-pressed', AVATAR.me[g.key]); b.addEventListener('click', () => flip(g)); more.append(b); } }
      if (list) { const L = list.filter(q => !have(q)); if (q && !have(q)) foot.append(keyed('B', free() ? 'Take it home' : 'Buy it for ' + cost(q.g.price), () => buyThem([q]), 'go')); if (L.length > 1) foot.append(keyed('N', free() ? 'Take ' + (L.length > 2 ? 'all ' + L.length : 'both') + ' home' : 'Buy ' + (L.length > 2 ? 'all ' + L.length : 'both') + ' for ' + cost(owe(L)), () => buyThem(L))); } foot.append(keyed('Esc', 'Done', close));
    }
    function step(n) { const L = rows(); if (!L.length) return; sel = (sel + n + L.length) % L.length; put(L[sel]); }
    function goTab(t) { tab = t; sel = Math.max(0, rows().findIndex(isOn)); draw(); see(tab === 'looks' ? null : { key: tab }); }
    function close() { if (dressing !== me) return; dressing = null; el.remove(); document.body.classList.remove('dressing'); STORE.save(); if (o.done) o.done(JSON.stringify(AVATAR.me) !== start); }
    const me = { close, get wide() { return Math.min(0.4, el.getBoundingClientRect().width / innerWidth); }, turn: a => { if (o.turn) o.turn(a); }, hold: n => { turning = n; }, frame(dt) { if (turning) me.turn(turning * 2.4 * dt); },
      key(e) {
        const c = e.code, T = n => { if (tabs.length > 1) goTab(tabs[(tabs.indexOf(tab) + n + tabs.length) % tabs.length]); }; if (c === 'KeyA' || c === 'KeyD') { turning = c === 'KeyA' ? 1 : -1; return; } if (c === 'KeyW' || c === 'ArrowUp') step(-1); else if (c === 'KeyS' || c === 'ArrowDown') step(1); else if (c === 'ArrowLeft') recolor(-1); else if (c === 'ArrowRight') recolor(1);
        else if (e.repeat) return; else if (c === 'Escape' || c === 'KeyE') close(); else if (c === 'Tab' || c === 'PageDown' || c === 'KeyX') T(e.shiftKey ? -1 : 1); else if (c === 'PageUp' || c === 'KeyQ') T(-1); else if (c === 'KeyT') { const f = flags()[0]; if (f) flip(f); } else if (list && c === 'KeyB') { const q = rows()[sel]; if (q && !have(q)) buyThem([q]); } else if (list && c === 'KeyN') buyThem(list.filter(q => !have(q)));
      } };
    dressing = me; sel = Math.max(0, rows().findIndex(isOn)); draw(); see(null); return me;
  }

  // ----------------------------------------------------------------------------- keys and the mouse, while the player is busy with clothes
  addEventListener('keydown', e => {
    if (!dressing && !on || e === born || e.ctrlKey || e.metaKey || e.altKey || MODE !== 'drive' || e.code === 'KeyZ' || e.code === 'KeyT' && !dressing) return; const b = document.activeElement; if ((e.code === 'Enter' || e.code === 'Space') && b && b.closest && b.closest('#dress,#wares')) return;      // (a button that has been chosen with the keyboard)
    e.stopImmediatePropagation(); e.preventDefault(); audioKick(); if (dressing) { dressing.key(e); return; } if (on !== 'look') return; const c = e.code;
    if (c === 'KeyD' || c === 'ArrowRight') turnPiece(1); else if (c === 'KeyA' || c === 'ArrowLeft') turnPiece(-1); else if (c === 'KeyW' || c === 'ArrowUp') turnColor(1); else if (c === 'KeyS' || c === 'ArrowDown') turnColor(-1); else if (e.repeat) return; else if (c === 'KeyE' || c === 'Enter') take(); else if (c === 'KeyB') buy(); else if (c === 'KeyQ') tryOn(); else if (c === 'Escape' || c === 'KeyF') stop();
  }, true);
  addEventListener('keyup', e => { if (dressing && (e.code === 'KeyA' || e.code === 'KeyD')) dressing.hold(0); });
  let drag = null; addEventListener('pointerdown', e => { if ((dressing || on === 'look') && !(e.target.closest && e.target.closest('button,a,input,#dress,#wares'))) drag = e.clientX; });
  addEventListener('pointermove', e => { if (drag === null) return; const d = e.clientX - drag; drag = e.clientX; if (dressing) dressing.turn(-d * 0.008); else hand.v += d * 0.02; }); for (const n of ['pointerup', 'pointercancel', 'blur']) addEventListener(n, () => { drag = null; if (n === 'blur' && dressing) dressing.hold(0); });

  function frame(dt) {             // once a picture, before it is drawn
    dt = Math.min(0.05, Math.max(0.001, dt)); for (const S of SITES.values()) if (S.go) { stocked(S); break; } if (hello > 0 && (hello -= dt) <= 0 && site) say(['Hi there. Look around as long as you like', ...(site.fits.length ? ['Hello. The fitting rooms are at the back', 'Good to see you. Everything on the rails can be tried on'] : ['Hello. Pick up whatever you like and have a look', 'Good to see you. Just ask if you need anything'])][Math.floor(Math.random() * 3)]); if (bagOf && !AFOOT) carry(false); if (dressing) dressing.frame(dt); if (!held) return; if (on === 'look' && hand.q) place(dt); else if (on === 'fit') before(dt); else if (on === 'try') facing(dt);
    const k = 1 - Math.exp(-dt * (on === 'look' ? 7 : 4.5)); cur.p.lerp(eye.p, k); cur.l.lerp(eye.l, k); cur.f += (eye.f - cur.f) * k; camera.up.set(0, 1, 0); camera.position.copy(cur.p); camera.lookAt(cur.l); if (Math.abs(camera.fov - cur.f) > 0.02) { camera.fov = cur.f; camera.updateProjectionMatrix(); } camPos.copy(camera.position);
    FOOT.fig.show(on !== 'look' || _v.set(-P.x, FOOT.feet + 1.4, P.z).distanceTo(camera.position) > 2.2 );      // (they are where the camera is: only what they hold is seen)
  }
  return { GOODS, STOCK, swaps, picker, tint, tryOn, dress, has, where, owned, clean, frame, wear, color, pay, arm, look, fit, stop, down, get on() { return on; }, get dressing() { return !!dressing; }, get site() { return site; }, state: () => ({ on, arm: arm.map(q => q.g.id + ':' + q.c), rack: rack && rack.m.id, piece: hand.q && hand.q.g.name, list: rack && rack.list.map(q => q.g.name + ' ' + tone(q)[0]), site: site && site.racks.map(R => R.m.id + ': ' + R.list.map(q => q.g.id).join(' ')), owned: mine().length }) };
})();
