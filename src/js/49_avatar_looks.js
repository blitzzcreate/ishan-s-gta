// =====================================================================================
// Ready-made looks for the player's character (49_avatar.js): whole outfits, each with a name. What an outfit does not name is as it was to begin with; who wears it stays who they are.
// =====================================================================================
{
  const L = AVATAR.look, white = 0xf2f2f0, cream = 0xe6dcc4, stone = 0xb9b2a4, gray = 0x6f7378, coal = 0x2b2f35, black = 0x15161a, navy = 0x1f2c4d, indigo = 0x27344f, faded = 0x4a6488, pale = 0x8199b5, olive = 0x565a38, green = 0x2f5a45, teal = 0x1f6f73, tan = 0xb08a5a, khaki = 0xb09a74, brown = 0x4f3726, red = 0xa0282d, wine = 0x5c1c2a, rust = 0xc9602c, gold = 0xc39a2e;
  L('Pink hoodie', { top: 'hoodie', topC: 0xff5fa8, legs: 'jeans', legsC: 0x23262b, shoes: 'sneakers', shoesC: 0xe8e6e0, shoes2: coal });
  L('Weekend', { top: 'tee', topC: white, print: 'mountains', printC: 0x35609c, legs: 'jeans', legsC: indigo, shoes: 'sneakers', shoesC: white, shoes2: green, watch: 'digital', watchC: black });
  L('Coffee run', { top: 'turtle', topC: black, coat: 'longcoat', coatC: tan, legs: 'slim', legsC: 0x1b1c20, shoes: 'ankle', shoesC: 0x2c1c14, shoes2: 0x141416, socksC: coal, neck: 'scarf', neckC: 0x8a8f96, watch: 'classic', watchC: 0x4a2c1a });
  L('Track day', { top: 'tee', topC: white, coat: 'leather', coatC: black, legs: 'slim', legsC: 0x1b1c20, shoes: 'boots', shoesC: 0x2a2320, shoes2: 0x1b1b1d, socksC: coal, gloves: 'driving', glovesC: 0x3a2418, watch: 'diver', watchC: 0xb4b8bd });
  L('Rainy day', { top: 'sweater', topC: navy, coat: 'raincoat', coatC: 0xd3a531, legs: 'slim', legsC: indigo, shoes: 'ankle', shoesC: 0x3a4a3c, shoes2: 0x2a2f2a, socksC: gray, hat: 'beanie', hatC: gray });
  L('Trailhead', { top: 'longtee', topC: 0x8a5a3c, coat: 'fleece', coatC: cream, coat2: teal, legs: 'cargo', legsC: olive, shoes: 'hikers', shoesC: 0x6b5640, shoes2: 0x3c4650, socksC: gray, bag: 'backpack', bagC: green, watch: 'digital', watchC: olive, hat: 'cap', hatC: 0x3c4a3c });
  L('Office', { top: 'shirt', topC: white, tuck: true, coat: 'blazer', coatC: 0x2b2f38, legs: 'suit', legsC: 0x2b2f38, shoes: 'dress', shoesC: 0x3a2016, shoes2: 0x1a1412, socksC: navy, watch: 'classic', watchC: 0x4a2c1a });
  L('Game night', { top: 'jersey', topC: green, top2: gold, printC: white, word: 'KIRKLAND', num: '23', legs: 'joggers', legsC: gray, shoes: 'hightops', shoesC: white, shoes2: green });
  L('Workshop', { top: 'flannel', topC: red, top2: 0x1c1d22, legs: 'ripped', legsC: faded, shoes: 'boots', shoesC: 0x8a5c34, shoes2: 0x5b4630, socksC: gray, gloves: 'work', glovesC: tan });
  L('Skate park', { top: 'hoodie', topC: rust, print: 'bolt', printC: cream, legs: 'wide', legsC: pale, shoes: 'skate', shoesC: navy, shoes2: black, hat: 'beanie', hatC: black });
  L('Morning run', { top: 'tank', topC: teal, legs: 'leggings', legsC: 0x1b1c20, shoes: 'runners', shoesC: 0x5d6672, shoes2: 0xe06a3a, socks: 'low', watch: 'smart', watchC: black, bag: 'belt', bagC: black, phones: 'buds' });
  L('Garden party', { top: 'dress', topC: navy, top2: 0xe58a9a, pattern: 'flowers', legs: 'leggings', legsC: 0x1b1c20, socks: 'none', shoes: 'flats', shoesC: wine, shoes2: 0x2a2320, neck: 'pendant', neckC: 0xc9a24a, bag: 'tote', bagC: cream });
  L('Team jacket', { top: 'tee', topC: gray, pattern: 'marl', coat: 'varsity', coatC: navy, coat2: cream, word: 'KIRKLAND', legs: 'chinos', legsC: khaki, shoes: 'sneakers', shoesC: white, shoes2: navy });
  L('Snow day', { top: 'sweater', topC: cream, coat: 'puffer', coatC: rust, legs: 'slim', legsC: indigo, shoes: 'hikers', shoesC: 0x5a4632, shoes2: 0x2f343a, socksC: cream, gloves: 'winter', glovesC: 0x2b2f35, neck: 'plaidscarf', neckC: red, hat: 'beanie', hatC: cream });
  L('Festive', { top: 'tunic', topC: teal, top2: 0xe6c87a, legs: 'suit', legsC: cream, shoes: 'loafers', shoesC: 0x6b4630, shoes2: 0x2a1c14, socks: 'none' });
  L('Road crew', { top: 'hoodie', topC: gray, coat: 'workvest', coatC: 0xc8e02a, coat2: 0xe06a26, legs: 'jeans', legsC: indigo, shoes: 'boots', shoesC: 0x9a6a3a, shoes2: 0x5b4630, socksC: gray, gloves: 'work', glovesC: 0xb9a06a, hat: 'hardhat', hatC: gold });
  L('Open mic', { top: 'tee', topC: black, print: 'wave', printC: 0x7fb0c4, coat: 'denimjacket', coatC: faded, legs: 'slim', legsC: 0x1b1c20, shoes: 'hightops', shoesC: black, shoes2: black, bag: 'guitar', bagC: 0x1c1d20 });
  L('Library', { top: 'blouse', topC: cream, tuck: true, legs: 'pleated', legsC: wine, legsP: 'plaid', legs2: navy, socks: 'knee', socksC: navy, shoes: 'loafers', shoesC: 0x4a2420, shoes2: 0x1a1412, bag: 'messenger', bagC: brown });
  L('Beach town', { top: 'shirt', topC: 0x8fb4d6, top2: white, pattern: 'flowers', legs: 'shorts', legsC: 0xc2b8a3, socks: 'none', shoes: 'sandals', shoesC: coal, shoes2: 0x8a6a48, glasses: 'aviators' });
  L('Night shift', { top: 'tee', topC: coal, coat: 'bomber', coatC: olive, legs: 'joggers', legsC: 0x1b1c20, legsP: 'marl', shoes: 'sneakers', shoesC: 0x2b2f35, shoes2: 0x15161a, bag: 'sling', bagC: black });
  L('Sunday market', { top: 'crop', topC: 0xb5532e, legs: 'midi', legsC: green, legsP: 'flowers', legs2: 0xe6c87a, socks: 'none', shoes: 'sandals', shoesC: brown, shoes2: 0x9a7650, bag: 'tote', bagC: cream, neck: 'chain', neckC: 0xc9a24a });
}
