// =====================================================================================
// What there is to eat and drink. Every place in the towns has a kitchen, told by what the map says about it (its cuisines, what kind of place it is) and by its name, and every kitchen has a card: sections of
// dishes, each with a name, a line about it and a price as they are around here. What a line begins with is the plate that is put on the table for it (tools/rooms/food), so that nobody ever gets something else than
// they ordered; after a slash, the same plate in other colors (TINTS).
//   KITCHEN.of(poi)          the kitchens of a place, the main one first
//   KITCHEN.menu(poi)        its card, the same every time: { name, short, kitchen, style, sections: [{ name, items: [item] }], items: [all of them], serve, music, loud, real }. poi: { name, cu, am, k } as the map has it
//                            Where it is known what the place of that name is like in life (37_likeness.js: eat), that goes before what the map says: its real dishes and prices as far as they are public (real: true), or what people go there for, its kitchens, how dear it is, whether one orders at the counter, its music
//                            item: { n: its number on the card, food, tint, name, text, price, course: 'drink' 'first' 'main' 'sweet', hot, how: 'fork' 'spoon' 'sticks' 'hand' 'drink', bites, make: seconds in the kitchen, own: the dish of the house }
//   KITCHEN.FOOD             the plates: how each is eaten, in how many bites, and so on
//   KITCHEN.second(place, mark)      a store with two counters has two cards: who sells at that one (as the map would have it), or null
// =====================================================================================
const KITCHEN = (() => {
  // ---- the plates. [how it is eaten, in how many bites or sips, when it comes (drink, first, main, sweet), hot, seconds it takes to make while somebody waits for it]
  const FOOD = {}; for (const [k, how, bites, course, hot, make] of [
    ['latte', 'drink', 6, 'drink', 1, 8], ['mug', 'drink', 6, 'drink', 1, 4], ['espresso', 'drink', 3, 'drink', 1, 7], ['iced', 'drink', 7, 'drink', 0, 7], ['tea', 'drink', 7, 'drink', 1, 6], ['boba', 'drink', 8, 'drink', 0, 9], ['juice', 'drink', 7, 'drink', 0, 7], ['soda', 'drink', 7, 'drink', 0, 4], ['water', 'drink', 7, 'drink', 0, 2],
    ['beer', 'drink', 8, 'drink', 0, 6], ['wine_red', 'drink', 7, 'drink', 0, 5], ['wine_white', 'drink', 7, 'drink', 0, 5], ['cocktail', 'drink', 6, 'drink', 0, 9],
    ['soup', 'spoon', 7, 'first', 1, 7], ['salad', 'fork', 7, 'first', 0, 7], ['springrolls', 'hand', 6, 'first', 1, 8], ['hummus', 'hand', 7, 'first', 0, 6], ['tapas', 'fork', 7, 'first', 0, 8], ['pretzel', 'hand', 6, 'first', 1, 6], ['guac', 'hand', 7, 'first', 0, 6],
    ['burger', 'hand', 7, 'main', 1, 11], ['sandwich', 'hand', 7, 'main', 0, 9], ['wrap', 'hand', 7, 'main', 1, 9], ['burrito', 'hand', 7, 'main', 1, 9], ['tacos', 'hand', 6, 'main', 1, 9], ['hotdog', 'hand', 6, 'main', 1, 7], ['chicken', 'hand', 7, 'main', 1, 10], ['pizza', 'hand', 8, 'main', 1, 12], ['pepperoni', 'hand', 8, 'main', 1, 12],
    ['pasta', 'fork', 8, 'main', 1, 11], ['steak', 'fork', 8, 'main', 1, 13], ['salmon', 'fork', 7, 'main', 1, 12], ['fishchips', 'fork', 7, 'main', 1, 11], ['kebab', 'fork', 8, 'main', 1, 11], ['curry', 'spoon', 8, 'main', 1, 11], ['biryani', 'spoon', 8, 'main', 1, 11], ['eggs', 'fork', 7, 'main', 1, 9], ['pancakes', 'fork', 7, 'main', 1, 10],
    ['ramen', 'sticks', 8, 'main', 1, 11], ['pho', 'sticks', 8, 'main', 1, 10], ['noodles', 'sticks', 8, 'main', 1, 10], ['padthai', 'sticks', 8, 'main', 1, 10], ['friedrice', 'spoon', 8, 'main', 1, 9], ['teriyaki', 'sticks', 8, 'main', 1, 10], ['poke', 'sticks', 8, 'main', 0, 8], ['sushi', 'sticks', 8, 'main', 0, 11], ['tempura', 'sticks', 7, 'main', 1, 10], ['dumplings', 'sticks', 6, 'main', 1, 9], ['hotpot', 'sticks', 9, 'main', 1, 10],
    ['croissant', 'hand', 6, 'sweet', 0, 4], ['bagel', 'hand', 6, 'sweet', 0, 6], ['donut', 'hand', 5, 'sweet', 0, 4], ['muffin', 'hand', 5, 'sweet', 0, 4], ['cinnamon', 'fork', 6, 'sweet', 1, 6], ['cake', 'fork', 6, 'sweet', 0, 5], ['cheesecake', 'fork', 6, 'sweet', 0, 5], ['cone', 'hand', 8, 'sweet', 0, 7], ['cup', 'spoon', 7, 'sweet', 0, 7], ['mango', 'spoon', 7, 'sweet', 0, 7],
    ['coldcup', 'drink', 8, 'drink', 0, 7], ['bites', 'hand', 7, 'first', 1, 5], ['corndog', 'hand', 6, 'main', 1, 8], ['jianbing', 'hand', 7, 'main', 1, 10], ['squarepizza', 'hand', 7, 'main', 1, 9], ['mac', 'fork', 7, 'main', 1, 6], ['orangechicken', 'fork', 8, 'main', 1, 6], ['mochidonut', 'hand', 6, 'sweet', 0, 4], ['coconutjar', 'spoon', 7, 'sweet', 0, 5], ['crepecake', 'fork', 6, 'sweet', 0, 5]      // (what the counters in the mall sell)
  ]) FOOD[k] = { food: k, how, bites, course, hot: !!hot, make };
  const LATER = new Set(['pepperoni', 'cheesecake', 'cinnamon', 'biryani', 'guac', 'tempura', 'coldcup', 'bites', 'corndog', 'jianbing', 'squarepizza', 'mac', 'orangechicken', 'mochidonut', 'coconutjar', 'crepecake']), pack = f => !!document.getElementById('pack:prop_food_' + f); let many = null;
  // Whether a plate can be brought: where the page has packs of most dishes (53_pack.js), only what is among them is on a card; else plain shapes stand in for all but those that do not look like anything without theirs (LATER)
  const have = f => { if (many === null && document.readyState !== 'loading') many = document.querySelectorAll('script[id^="pack:prop_food_"]').length > 60; return many ? pack(f) : !LATER.has(f) || pack(f); };

  // ---- the same plate in other colors: which of its parts (its materials: sauce, scoop, scoop2, glaze, liquid) are what color
  const TINTS = {      // (plate: not another color but another plate, prop_food_<food>_<plate>, where the page has it: a cake is another one all through)
    'crepecake/matcha': { plate: 'tea' }, 'crepecake/choc': { plate: 'choc' }, 'crepecake/rose': { plate: 'rose' },
    'latte/mocha': { liquid: '#5a3521' }, 'latte/matcha': { liquid: '#93a75a' }, 'latte/chai': { liquid: '#b98352' }, 'latte/cocoa': { liquid: '#4f2c1c' }, 'latte/fog': { liquid: '#c7a27c' },
    'iced/black': { liquid: '#1d0f09' }, 'iced/thai': { liquid: '#c9601d' }, 'iced/viet': { liquid: '#8a5634' }, 'iced/matcha': { liquid: '#8fa858' },
    'tea/green': { liquid: '#b9b05a' }, 'tea/oolong': { liquid: '#a85a1e' }, 'tea/herb': { liquid: '#d6a53c' }, 'tea/red': { liquid: '#8e2a18' },
    'boba/brown': { liquid: '#a8754a' }, 'boba/taro': { liquid: '#a489b8' }, 'boba/matcha': { liquid: '#93ab5c' }, 'boba/thai': { liquid: '#d0702e' }, 'boba/mango': { liquid: '#eaa52c' }, 'boba/passion': { liquid: '#e0a21f' }, 'boba/peach': { liquid: '#e2955a' }, 'boba/berry': { liquid: '#d2545c' },
    'juice/green': { liquid: '#5f8f2d' }, 'juice/red': { liquid: '#b3202f' }, 'juice/carrot': { liquid: '#e06a14' }, 'juice/berry': { liquid: '#7d2a4d' }, 'juice/mango': { liquid: '#eda733' }, 'juice/lassi': { liquid: '#f2c56a' }, 'juice/cream': { liquid: '#eee3cf' }, 'juice/pink': { liquid: '#e58a86' }, 'juice/guava': { liquid: '#ec8a5c' },
    'soda/lemon': { liquid: '#efe29a' }, 'soda/tea': { liquid: '#9a4a17' }, 'soda/ginger': { liquid: '#e6cf8e' }, 'soda/pink': { liquid: '#e2747c' }, 'soda/clear': { liquid: '#eef2f2' }, 'soda/green': { liquid: '#a9c46a' },
    'beer/amber': { liquid: '#a4480f' }, 'beer/stout': { liquid: '#120805' }, 'beer/wheat': { liquid: '#e3b04c' }, 'beer/cider': { liquid: '#e0b95c' },
    'cocktail/lime': { liquid: '#cfd79a' }, 'cocktail/red': { liquid: '#a9210f' }, 'cocktail/clear': { liquid: '#e9efe8' }, 'cocktail/orange': { liquid: '#e2701a' }, 'cocktail/pink': { liquid: '#e08a86' },
    'soup/cream': { sauce: '#e9dcc0' }, 'soup/lentil': { sauce: '#c78a34' }, 'soup/pepper': { sauce: '#6b3a1c' }, 'soup/green': { sauce: '#7f9048' }, 'soup/miso': { sauce: '#b98a4c' },
    'curry/red': { sauce: '#a3270f' }, 'curry/green': { sauce: '#8d9c4a' }, 'curry/saag': { sauce: '#41552a' }, 'curry/yellow': { sauce: '#d79a23' }, 'curry/brown': { sauce: '#7a431c' }, 'curry/cream': { sauce: '#d9b27a' },
    'pasta/pesto': { sauce: '#5f7a2e' }, 'pasta/meat': { sauce: '#8a3417' },
    'ramen/miso': { sauce: '#b9803f' }, 'ramen/shoyu': { sauce: '#7d4a22' }, 'ramen/spicy': { sauce: '#b2370f' }, 'pho/spicy': { sauce: '#b5481a' }, 'hotpot/spicy': { sauce: '#a8240c' }, 'hotpot/tomato': { sauce: '#c8502a' },
    'cone/vanilla': { scoop: '#f1e6cc', scoop2: '#f1e6cc' }, 'mochidonut/pink': { glaze: '#ec8fa6' }, 'mochidonut/choc': { glaze: '#3a2016' }, 'mochidonut/sesame': { glaze: '#e9e4d8' }, 'mochidonut/taro': { glaze: '#a98cc4' }, 'coconutjar/mango': { sauce: '#f2ae2c' }, 'coconutjar/berry': { sauce: '#d9485c' }, 'coconutjar/sesame': { sauce: '#3f3b3a' }, 'coconutjar/taro': { sauce: '#9d86bd' }, 'coconutjar/matcha': { sauce: '#8fae5a' }, 'corndog/hot': { sauce: '#b3241a' }, 'squarepizza/white': { sauce: '#ece2c8' }, 'squarepizza/pork': { sauce: '#8e3b22' }, 'orangechicken/beef': { sauce: '#5a2c18' },
    'donut/choc': { glaze: '#3b2015' }, 'donut/pink': { glaze: '#e99ab0' }, 'donut/maple': { glaze: '#b9793f' }, 'donut/matcha': { glaze: '#9db36a' },
    'cone/choc': { scoop: '#5b3522', scoop2: '#efe1c0' }, 'cone/berry': { scoop: '#e39aa4', scoop2: '#f1e3c6' }, 'cone/mint': { scoop: '#a9d6b5', scoop2: '#5b3522' }, 'cone/pistachio': { scoop: '#a9b56c', scoop2: '#e9d6b0' }, 'cone/mango': { scoop: '#efab3f', scoop2: '#f1e3c6' }, 'cone/coffee': { scoop: '#b98d62', scoop2: '#5b3522' }, 'cone/lavender': { scoop: '#b9a6cf', scoop2: '#f3e8cf' },
    'cup/berry': { scoop: '#e39aa4', scoop2: '#f1e3c6' }, 'cup/mint': { scoop: '#a9d6b5', scoop2: '#5b3522' }, 'cup/pistachio': { scoop: '#a9b56c', scoop2: '#e9d6b0' }, 'cup/matcha': { scoop: '#8fa65a', scoop2: '#8fa65a' }, 'cup/mango': { scoop: '#efab3f', scoop2: '#efab3f' }, 'cup/lemon': { scoop: '#f3eab0', scoop2: '#e39aa4' }, 'cup/coffee': { scoop: '#b98d62', scoop2: '#5b3522' }
  };

  // ---- drinks that many places have
  const POUR = {
    soft: `
soda | Cola | Tall, over ice | 3.75
soda/lemon | Lemonade | Squeezed here | 4.5
soda/tea | Iced tea | Black tea, a wedge of lemon | 4`,
    wine: `
wine_red | Washington red | A Columbia Valley blend | 13
wine_white | Pinot gris | Oregon, crisp and pale | 12`,
    coffee: `
mug | Coffee | Refills are on us | 3.75
latte | Latte | Double shot, steamed milk | 5.5`
  };

  // ---- the cards. = a section; | parts of a line: plate/colors | name | about it | price; ! in front: the dish of the house, always on the card; {N}: the place's name as in "Toshi's", {n}: just the name; +name: drinks from above
  const CARDS = {
    coffee: `
= Coffee
!latte | {N} latte | Double shot, steamed milk, a leaf poured on top | 5.75
latte | Cappuccino | Equal parts espresso, milk and foam | 5.5
latte | Flat white | Smaller, stronger, silkier | 5.5
latte/mocha | Mocha | Dark chocolate melted into the shot | 6.25
mug | House drip | Whatever we roasted this week | 3.75
espresso | Espresso | Two ounces, no hurry | 3.75
= Cold
iced | Iced latte | Over big cubes, so it stays strong | 6
iced/black | Cold brew | Steeped for eighteen hours | 5.25
= Not coffee
latte/matcha | Matcha latte | Whisked to order, barely sweet | 6.5
latte/chai | Chai latte | Black tea, cardamom, ginger, milk | 5.95
latte/cocoa | Hot chocolate | The real thing, not too sweet | 4.95
tea | Pot of tea | Earl Grey or English breakfast | 4.5
= From the case
croissant | Butter croissant | Baked this morning | 4.75
muffin | Blueberry muffin | Berries from the Skagit Valley | 4.5
bagel | Bagel and cream cheese | Toasted, a thick layer | 5.25
cake | Chocolate cake | A tall slice | 7.5
sandwich | Turkey and cheddar | Lettuce, tomato, toasted bread | 11.5`,

    tea: `
= By the pot
!tea | {N} Earl Grey | Black tea with bergamot | 6.5
tea/green | Jasmine green | Rolled by hand, opens in the pot | 7
tea/oolong | Roasted oolong | Nutty and round, good for three pours | 7.5
tea/herb | Chamomile | With honey, no caffeine | 6
tea/red | Hibiscus and rose hip | Tart, ruby red | 6
= By the cup
latte/matcha | Matcha latte | Stone-ground, whisked to order | 6.75
latte/fog | London fog | Earl Grey, vanilla, steamed milk | 6.25
soda/tea | Iced black tea | Brewed cold overnight | 4.75
latte | Latte | For whoever came along for coffee | 5.5
= With it
cake | Chocolate cake | Dark, and not very sweet | 8
croissant | Butter croissant | Warm | 5
muffin | Blueberry muffin | Baked in the back | 4.5
donut | Glazed doughnut | Plain and good | 4`,

    boba: `
= Milk tea
!boba | {N} milk tea | Black tea, milk, chewy pearls | 6.25
boba/brown | Brown sugar milk | Warm pearls, cold milk, dark syrup | 6.95
boba/taro | Taro milk tea | Purple and nutty | 6.75
boba/matcha | Matcha milk tea | From Uji, not too sweet | 6.95
boba/thai | Thai milk tea | Strong, orange, sweet | 6.5
= Fruit tea
boba/mango | Mango green tea | Real mango, jasmine tea | 6.75
boba/passion | Passion fruit tea | Sharp and sunny | 6.5
boba/peach | Peach oolong | Roasted tea, ripe peach | 6.75
boba/berry | Strawberry tea | Crushed berries on the bottom | 6.95
= Hot
tea/oolong | Oolong | Roasted, straight up | 4.5
latte/matcha | Matcha latte | Foamed milk on top | 6.25
= To eat
mango | Mango bowl | Mango, coconut milk, a little rice | 8.5
donut/matcha | Matcha doughnut | One, or you will want two | 4.25`,

    bakery: `
= Out of the oven
!croissant | {N} croissant | Twenty-seven layers, baked at five | 4.75
muffin | Blueberry muffin | Lemon in the crumb | 4.5
donut/choc | Chocolate doughnut | Still soft | 4.25
cake | Chocolate gateau | One thick slice | 8
= Breakfast and lunch
eggs | Eggs and bacon | Toast from our own bread | 15.5
pancakes | Pancakes | A stack, butter, maple syrup | 14
sandwich | Ham and Gruyère | Country bread, lettuce, tomato | 13.5
soup | Tomato soup | With the heel of a loaf | 9
salad | Green salad | Cucumber, tomato, feta | 11
= To drink
latte | Café au lait | A big cup | 5.5
espresso | Espresso | Short and dark | 3.75
juice | Orange juice | Pressed when you ask | 6
tea | Tea | A pot of it | 4.5`,

    donut: `
= Doughnuts
!donut | {N} glazed | Raised overnight, glazed warm | 3.5
donut/choc | Chocolate ring | Dark icing, still soft | 3.75
donut/pink | Pink frosted | The one in the window | 3.75
donut/maple | Maple | Real syrup in the glaze | 4
= Coffee and such
mug | Drip coffee | Made for dunking | 3.5
latte | Latte | Double shot, steamed milk | 5.25
latte/cocoa | Hot chocolate | For the cold months, all nine of them | 4.75
iced | Iced latte | Over big cubes | 5.75
= Cold
juice | Orange juice | Fresh | 5
soda/lemon | Lemonade | Squeezed here | 4.25`,

    bagel: `
= Bagels
!bagel | {N} everything bagel | Boiled, baked, plenty of cream cheese | 5.95
bagel | Sesame, plain schmear | Crisp outside, chewy inside | 5.5
bagel | Poppy, chive cream cheese | Chives cut this morning | 5.95
= Something more
sandwich | Turkey club | Bacon, lettuce, tomato | 13.5
sandwich | Ham and Swiss | Mustard, lettuce, tomato | 12.5
eggs | Two eggs, bacon, toast | Sunny side up | 13
= To drink
mug | Drip coffee | Strong enough for a Monday | 3.5
latte | Latte | Double shot, steamed milk | 5.25
iced/black | Cold brew | Steeped overnight | 5
juice | Orange juice | Fresh | 5.5
= Sweet
muffin | Blueberry muffin | Big top | 4.25
cake | Chocolate cake | By the slice | 6.5`,

    breakfast: `
= Breakfast, all day
!eggs | {N} breakfast | Two eggs, bacon, toast, potatoes | 17
pancakes | Buttermilk pancakes | Butter, warm syrup | 15
cinnamon | Cinnamon roll | Iced, bigger than it needs to be | 9
bagel | Bagel and cream cheese | Toasted | 7
= Later on
burger | Cheeseburger | American cheese, pickles, fries | 18
sandwich | Turkey club | Bacon, lettuce, tomato, toasted | 17
chicken | Fried chicken | Buttermilk brine, fries | 19
salmon | Grilled salmon | Lemon, vegetables | 26
steak | New York strip | Potatoes, greens, any time of night | 39
= On the side
soup/cream | Clam chowder | With bread to tear | 11
salad | House salad | Tomato, cucumber, feta | 12
= Sweet
cake | Chocolate cake | Four forks if you ask | 9
cup | Sundae | Two scoops and a spoon | 8
= To drink
+coffee
juice | Orange juice | Squeezed | 6
soda | Cola | Free refills | 3.75`,

    sandwich: `
= Sandwiches
!sandwich | {N} club | Turkey, bacon, lettuce, tomato | 13.5
sandwich | Ham and cheese | Black Forest ham, Swiss, mustard | 12.5
sandwich | BLT with turkey | Thick bacon, ripe tomato | 13
sandwich | Roast turkey | Cheddar, lettuce, a little mayo | 12.5
wrap | Chicken wrap | Greens, garlic sauce, warm bread | 13
= On the side
soup | Tomato soup | Good for dipping | 6.5
soup/cream | Clam chowder | Fridays, and all other days | 7.5
salad | Garden salad | Cucumber, tomato, feta | 9.5
= Sweet
muffin | Blueberry muffin | Baked today | 4
donut/choc | Chocolate doughnut | The last one goes fast | 3.75
= To drink
+soft
mug | Coffee | Hot and plain | 3.25`,

    deli: `
= From the counter
!sandwich | {N} pastrami | Rye bread, tomato, a pickle | 18
sandwich | Turkey club | Toasted, bacon, lettuce | 17
bagel | Bagel and cream cheese | Everything on it | 8
eggs | Two eggs any style | Bacon, toast, potatoes | 15
pancakes | Pancakes | With butter and syrup | 14
burger | Diner burger | Pickles, onions, fries | 17
= Soup and salad
soup | Tomato soup | Like someone's grandmother made it | 9
soup/lentil | Split pea soup | Thick, bread on the side | 9
salad | Chopped salad | Tomato, cucumber, feta | 13
= Sweet
cake | Chocolate layer cake | From the glass case | 9
cheesecake | New York cheesecake | Dense and plain | 9.5
= To drink
+coffee
soda | Cola | In a glass, with ice | 3.75
soda/ginger | Ginger ale | Settles everything | 4`,

    burger: `
= Burgers, with fries
!burger | {N} burger | Cheddar, lettuce, tomato, house sauce | 13.5
burger | Classic cheeseburger | American cheese, pickles, onion | 12.5
burger | Bacon burger | Smoked bacon, cheddar | 15
burger | Garden burger | Beans, beets and grains, no meat | 13
= Not a burger
chicken | Chicken tenders | Hand breaded, with fries | 13.5
hotdog | Hot dog | Griddled, mustard | 8.5
salad | Side salad | So you can say you had one | 8
= Sweet
cup | Sundae | Two scoops | 6.5
cone | Cone | Vanilla, two scoops | 5.5
= To drink
+soft
beer | Lager | Local, cold | 7.5`,

    hotdog: `
= Dogs
!hotdog | {N} dog | All beef, griddled, mustard | 8.5
hotdog | The plain one | Soft bun, nothing to prove | 7
hotdog | Late show dog | Onions under the mustard | 9
= Not a dog
burger | Burger | Cheese, pickles, fries | 12
chicken | Chicken strips | With fries | 11
pretzel | Soft pretzel | Coarse salt | 6
= To drink
+soft
beer | Lager | In a tall glass | 7`,

    chicken: `
= Chicken
!chicken | {N} fried chicken | Brined, floured twice, fries | 14.5
chicken | Hot chicken | Cayenne, honey, a warning | 15
chicken | Tenders and fries | Two sauces | 13.5
sandwich | Chicken club | Bacon, lettuce, tomato | 14
burger | Crispy burger | Pickles, slaw sauce, fries | 13
= On the side
salad | Garden salad | To cool down | 8
soup/cream | Corn chowder | Sweet corn, a little smoke | 7
= Sweet
cup | Sundae | Puts out the fire | 6
= To drink
+soft
beer | Lager | Local, cold | 7`,

    pizza: `
= Pizza, baked on stone
!pizza | {N} margherita | Tomato, fresh mozzarella, basil | 21
pepperoni | Pepperoni | The cups that crisp at the edge | 23
pizza | Garlic margherita | Roasted garlic under the cheese | 22
pizza | Four cheese | Tomato below, basil on top | 23
pasta | Spaghetti | Tomato, basil, that is all | 17
= Before
salad | House salad | Greens, tomato, cucumber, feta | 12
soup | Tomato soup | From the same tomatoes | 9
= Sweet
cake | Chocolate cake | A slice as tall as a hand | 9
cup | Gelato | Two scoops | 7.5
= To drink
beer/amber | Pale ale | Yakima hops | 8.5
beer | Pilsner | On tap | 8
wine_red | Red wine | Chianti, by the glass | 12
+soft`,

    italian: `
= Antipasti
salad | Insalata | Greens, tomato, cucumber, feta | 14
soup | Zuppa di pomodoro | Tomato and bread, warm | 12
tapas | Antipasto misto | Cured meat, cheese, olives | 21
= Primi e secondi
!pasta | Spaghetti {n} | Tomato, basil, as the house makes it | 23
pasta/meat | Spaghetti al ragù | Beef and pork, six hours | 26
pasta/pesto | Spaghetti al pesto | Basil, pine nuts, pecorino | 24
pizza | Margherita | Tomato, mozzarella, basil | 21
steak | Tagliata | Strip steak, potatoes, greens | 46
salmon | Salmone | Grilled, lemon, vegetables | 34
= Dolci
cake | Torta al cioccolato | Dark, one slice | 11
cup/pistachio | Gelato | Pistachio and vanilla | 9
= Da bere
wine_red | Chianti Classico | By the glass | 15
wine_white | Vermentino | Cold, a little salty | 14
cocktail/red | Negroni | Gin, vermouth, bitter orange | 16
espresso | Espresso | Standing up or sitting down | 4.5`,

    greek: `
= Mezedes
hummus | Hummus | Warm pita, falafel, olive oil | 12
salad | Greek salad | Tomato, cucumber, feta | 14
soup/cream | Avgolemono | Chicken, lemon, egg | 10
= From the grill
!kebab | {N} souvlaki | Two skewers, rice, tomato | 23
wrap | Gyro | Shaved meat, tzatziki, warm pita | 15
kebab | Lamb skewers | Oregano, lemon, rice | 27
salmon | Grilled salmon | Olive oil, lemon, vegetables | 28
= Sweet
cake | Chocolate cake | Because the kids asked | 9
cup/lemon | Lemon ice | Two scoops | 7
= To drink
wine_white | Assyrtiko | From Santorini, by the glass | 14
wine_red | Agiorgitiko | Soft and red | 13
beer | Lager | Ice cold | 7.5
mug | Greek coffee | Leave the last sip | 4.5
soda/lemon | Lemonade | With mint | 4.5`,

    turkish: `
= Meze
hummus | Hummus | Warm bread, falafel | 11
soup/lentil | Red lentil soup | Mint butter, lemon | 8.5
salad | Shepherd's salad | Tomato, cucumber, feta | 11
= Grill
!wrap | {N} döner | Carved to order, garlic sauce | 15
kebab | Adana kebab | Hand-minced lamb, rice | 22
kebab | Chicken shish | Yogurt marinade, rice | 20
= Sweet
cake | Chocolate cake | With tea | 8
= To drink
tea/red | Turkish tea | Strong, twice | 3.5
mug | Turkish coffee | Thick, with foam | 4.5
juice/red | Pomegranate juice | Dark and sharp | 6.5
juice/cream | Ayran | Yogurt, water, salt | 4.5
soda | Cola | Cold | 3.5`,

    persian: `
= To start
hummus | Hummus | Warm bread, falafel | 12
soup/green | Ash reshteh | Herbs, beans, noodles | 10
salad | Shirazi salad | Tomato, cucumber, lime | 11
= Kebab and stews, with saffron rice
!kebab | {N} koobideh | Two skewers, grilled tomato | 23
kebab | Joojeh | Chicken in saffron and lemon | 24
kebab | Barg | Filet, sliced thin | 32
curry/saag | Ghormeh sabzi | Herbs, lamb, dried lime | 23
curry/red | Gheymeh | Split peas, beef, tomato | 22
= Sweet
cup/pistachio | Saffron ice cream | Pistachio, rose water | 9
= To drink
tea | Persian tea | Cardamom, a sugar cube | 4
juice/cream | Doogh | Yogurt, mint, bubbles | 5
juice/red | Pomegranate juice | Unsweetened | 7`,

    afghan: `
= To start
hummus | Hummus | Warm flatbread | 11
springrolls | Boolani | Crisp pastry, potato, leeks | 11
soup/lentil | Lentil soup | Cumin, lemon | 9
= Grill and pot, with rice
!kebab | {N} kebab | Lamb and chicken, grilled tomato | 25
kebab | Chicken kebab | Garlic, turmeric, overnight | 21
wrap | Chapli wrap | Spiced beef, warm bread | 15
curry/saag | Sabzi | Spinach, garlic, bread | 18
curry/red | Qorma | Lamb, onions, tomato | 23
= To drink
tea/green | Green tea | With cardamom | 4
juice/mango | Mango lassi | Thick | 6
juice/cream | Doogh | Yogurt, mint, salt | 4.5
soda | Cola | Cold | 3.5`,

    lebanese: `
= Mezze
!hummus | {N} hummus | Whipped, warm pita, falafel | 13
salad | Fattoush | Tomato, cucumber, crisp bread | 13
soup/lentil | Lentil soup | Lemon at the end | 9
= Grill
kebab | Shish tawook | Chicken, garlic, rice | 22
kebab | Kafta | Parsley, onion, rice | 22
wrap | Shawarma | Pickles, garlic sauce | 15
salmon | Samak | Salmon, lemon, vegetables | 28
= Sweet
cup/pistachio | Pistachio ice cream | Stretchy, the old way | 9
= To drink
tea | Mint tea | A pot | 4.5
soda/lemon | Lemonade | Orange blossom water | 5
juice/red | Pomegranate juice | Sharp | 7
wine_red | Bekaa red | By the glass | 14`,

    indian: `
= Small plates
springrolls | Vegetable rolls | Crisp, tamarind on the side | 9
soup/lentil | Dal soup | Yellow lentils, cumin | 8
salad | Kachumber | Cucumber, tomato, lemon | 9
= Curries, with rice and naan
!curry | {N} butter chicken | Tomato, cream, fenugreek | 21
curry/red | Lamb rogan josh | Kashmiri chili, slow | 23
curry/saag | Saag paneer | Spinach, fresh cheese | 19
curry/yellow | Chana masala | Chickpeas, ginger | 17
curry/cream | Chicken korma | Cashews, cardamom, mild | 21
= Rice and tandoor
biryani | Hyderabadi biryani | Lamb, saffron, mint | 23
kebab | Seekh kebab | Minced lamb, rice | 22
kebab | Chicken tikka | Yogurt, chili, rice | 21
= Sweet
mango | Mango kheer | Rice pudding, mango | 8
= To drink
juice/lassi | Mango lassi | Yogurt and ripe mango | 6
latte/chai | Masala chai | Ginger, cardamom, milk | 4.5
beer | Lager | Large and cold | 8.5
soda/lemon | Nimbu pani | Lime, salt, sugar | 4.5`,

    french: `
= Pour commencer
soup | Soupe de tomate | With country bread | 13
salad | Salade maison | Cucumber, tomato, feta | 15
tapas | Charcuterie | Ham, sausage, cheese, cornichons | 24
= Les plats
!steak | Steak {n} | Shallot butter, potatoes, greens | 44
salmon | Saumon grillé | Lemon, vegetables | 35
burger | Burger du bistro | Gruyère, fries | 24
= Desserts
cake | Gâteau au chocolat | Bittersweet | 12
croissant | Croissant | At this hour? Why not | 5
= À boire
wine_red | Côtes du Rhône | By the glass | 15
wine_white | Sancerre | Flinty, cold | 18
cocktail/pink | Kir royal | Crème de cassis, sparkling | 15
espresso | Café | An espresso, of course | 4.5
latte | Café crème | Also after noon | 5.5`,

    spanish: `
= Tapas
!tapas | {N} tapas | Ham, manchego, olives, bread | 22
hummus | Garbanzo spread | Paprika, warm bread | 12
salad | Ensalada | Tomato, cucumber, cheese | 13
soup | Tomato soup | Sherry vinegar, bread | 11
= Platos
steak | Solomillo | Beef, potatoes, greens | 42
salmon | Salmón a la plancha | Lemon, olive oil | 32
friedrice | Arroz de la casa | Rice, egg, peas, shrimp | 26
= Postres
cake | Tarta de chocolate | With sea salt | 11
= Bebidas
wine_red | Rioja | By the glass | 14
wine_white | Albariño | From Galicia | 14
cocktail/red | Sangria | Red wine, orange | 13
beer | Caña | A small one, very cold | 7
espresso | Cortado | Just enough milk | 4.5`,

    mexican: `
= Para empezar
guac | Guacamole and chips | Mashed when you order | 13
soup | Tortilla soup | Tomato, chile, lime | 9
salad | Ensalada | Tomato, cucumber, queso | 12
= Tacos and more
!tacos | {N} tacos | Three, corn tortillas, onion, cilantro | 17
tacos | Tacos al pastor | Pork, pineapple, chile | 17
tacos | Tacos de pollo | Grilled chicken, salsa verde | 16
burrito | Carne asada burrito | Beans, rice, steak, salsa | 16
burrito | Bean and rice burrito | No meat, no regrets | 14
steak | Carne asada plate | Steak, potatoes, greens | 32
= Dulce
cup | Helado | Vanilla and chocolate | 8
= Para tomar
cocktail/lime | Margarita | Tequila, lime, salt | 14
beer | Lager with lime | Cold | 7.5
juice/cream | Horchata | Rice, cinnamon | 5
juice/pink | Agua fresca | Watermelon | 5
soda | Cola | Made with cane sugar | 4.5`,

    southwest: `
= To share
guac | Guacamole | Chips, lime, chile | 14
soup | Tortilla soup | Tomato, corn, ancho | 11
salad | Cactus salad | Tomato, cucumber, white cheese | 14
= Mains
!tacos | {N} tacos | Three, corn tortillas, pickled onion | 21
burrito | Smothered burrito | Red chile, cheese | 20
steak | Ancho steak | Potatoes, greens | 39
salmon | Chipotle salmon | Lime, vegetables | 32
burger | Green chile burger | Pepper jack, fries | 21
= Sweet
cake | Mexican chocolate cake | Cinnamon, chile | 11
= Drinks
cocktail/lime | House margarita | Tequila, lime, agave | 15
cocktail/orange | Paloma | Grapefruit, tequila | 14
beer/amber | Amber ale | On tap | 8.5
+soft`,

    peruvian: `
= Para picar
tapas | Piqueo | Small plates, the cook decides | 26
soup | Chupe | Tomato, chile, cream | 14
salad | Ensalada | Tomato, cucumber, fresh cheese | 14
= Fondos
!salmon | {N} salmon | Ají amarillo, lemon, vegetables | 38
steak | Lomo | Beef, potatoes, greens | 46
friedrice | Arroz chaufa | Fried rice, the Lima way | 27
kebab | Anticuchos | Skewers, rice, ají panca | 28
= Postre
cup/mango | Lúcuma ice cream | Two scoops | 11
= Bebidas
cocktail/clear | Pisco sour | Pisco, lime, egg white | 16
juice/berry | Chicha morada | Purple corn, clove | 7
wine_white | Torrontés | By the glass | 14
beer | Lager | Cold | 8`,

    brazilian: `
= To start
salad | Harvest salad | Tomato, cucumber, white cheese | 15
soup/cream | Lobster bisque | Cream, sherry | 16
= From the fire
!steak | {N} picanha | The cap of the sirloin, sea salt | 58
steak | Fraldinha | Bottom sirloin, potatoes, greens | 52
steak | Filet mignon | Potatoes, greens | 64
kebab | Frango | Chicken skewers, rice | 38
salmon | Salmon | Lemon, vegetables | 42
= Sweet
cake | Chocolate cake | Ask for two forks | 14
= Drinks
cocktail/lime | Caipirinha | Cachaça, lime, sugar | 16
wine_red | Malbec | By the glass | 17
wine_white | Sauvignon blanc | By the glass | 15
+soft`,

    steak: `
= To start
salad | House salad | Greens, tomato, cucumber, feta | 16
soup/cream | Clam chowder | Penn Cove clams | 15
soup | Tomato bisque | Bread, cream | 13
= Steaks, with potatoes and greens
!steak | {N} ribeye | Dry aged, 14 ounces | 72
steak | New York strip | 12 ounces | 64
steak | Filet mignon | 8 ounces, very tender | 68
= Not steak
salmon | King salmon | Lemon butter, vegetables | 46
burger | Steakhouse burger | Aged cheddar, fries | 27
= Sweet
cake | Chocolate cake | One plate, any number of forks | 14
cheesecake | Cheesecake | Cherries from Yakima | 14
= Bar
wine_red | Cabernet | Red Mountain, by the glass | 19
wine_white | Chardonnay | Columbia Valley | 16
cocktail | Old fashioned | Bourbon, bitters, orange peel | 18
cocktail/clear | Gin and tonic | Lime, big ice | 16
soda/clear | Sparkling water | With lime | 5`,

    seafood: `
= To start
soup/cream | Clam chowder | Potatoes, bacon, cream | 13
salad | Pier salad | Greens, tomato, cucumber, feta | 14
= From the water
!salmon | {N} salmon | Wild, grilled, lemon, vegetables | 38
fishchips | Cod and chips | Beer batter, tartar sauce | 25
poke | Tuna poke | Rice, avocado, sesame | 23
sushi | Raw bar plate | Nigiri and rolls, what came in | 29
= From the land
steak | Strip steak | Potatoes, greens | 49
burger | Dock burger | Cheddar, fries | 21
= Sweet
cake | Chocolate cake | Tall | 12
= To drink
wine_white | Sauvignon blanc | Made for fish | 14
wine_red | Pinot noir | Willamette Valley | 16
beer | Pilsner | On tap | 8
cocktail/lime | Daiquiri | Rum, lime, sugar | 15
+soft`,

    fondue: `
= To start
salad | House salad | Tomato, cucumber, feta | 13
tapas | Bread, cheese, cured meat | For dipping and waiting | 22
= Mains
!hotpot | {N} pot for one | Broth on the burner, beef, vegetables | 46
hotpot/tomato | Tomato broth pot | Mushrooms, shrimp, greens | 44
steak | Filet | Potatoes, greens | 54
salmon | Salmon | Lemon, vegetables | 42
= Sweet
cake | Chocolate cake | Three layers | 14
= Drinks
wine_white | Riesling | Off dry | 13
wine_red | Merlot | Washington | 14
cocktail/pink | Rose spritz | Sparkling, a little pink | 15
+soft`,

    japanese: `
= To start
dumplings | Shumai | Steamed, pork and shrimp | 11
soup/miso | Miso soup | Tofu, scallion | 5
salad | House salad | Cucumber, tomato, ginger dressing | 8
= Rice and noodles
!teriyaki | {N} chicken teriyaki | Charred, glazed, over rice | 17
teriyaki | Spicy teriyaki | The same, with an edge | 18
ramen | Tonkotsu ramen | Pork broth, soft egg | 18
friedrice | Fried rice | Egg, peas, scallion | 15
noodles | Yakisoba | Wok noodles, cabbage | 16
= Raw
sushi | Sushi set | Nigiri and a roll | 27
poke | Chirashi bowl | Fish over rice | 25
= To drink
tea/green | Green tea | A pot | 3.5
beer | Japanese lager | Cold, tall glass | 8
wine_white | Cold sake | Dry, by the cup | 11
soda | Cola | Cold | 3.5`,

    sushi: `
= Before
soup/miso | Miso soup | Tofu, scallion, seaweed | 5
salad | Sunomono | Cucumber, tomato, rice vinegar | 9
dumplings | Shumai | Steamed, in a basket | 11
= Sushi
!sushi | {N} set | Chef's choice, nigiri and a roll | 38
sushi | Salmon and tuna | Nigiri, and a tuna roll | 32
sushi | Today's board | Whatever is best this morning | 29
poke | Chirashi | Fish and avocado over rice | 31
= Cooked
teriyaki | Chicken teriyaki | Over rice | 19
tempura | Shrimp tempura | Light as paper | 21
ramen/shoyu | Shoyu ramen | Clear and brown | 18
= Sweet
cup/matcha | Matcha ice cream | Two scoops | 8
= To drink
tea/green | Sencha | A pot | 4
beer | Japanese lager | Tall glass | 8.5
wine_white | Junmai sake | Cold, in a small cup | 14
cocktail/clear | Yuzu highball | Whisky, soda, citrus | 14`,

    ramen: `
= Ramen
!ramen | {N} tonkotsu | Pork bones, eighteen hours, soft egg | 18.5
ramen/shoyu | Shoyu ramen | Clear broth, soy | 17.5
ramen/miso | Miso ramen | Hokkaido style | 18.5
ramen/spicy | Spicy ramen | Chili oil, garlic | 19
= Next to it
dumplings | Shumai | Steamed | 9.5
friedrice | Fried rice | Egg, scallion, pork | 13
chicken | Karaage | Fried chicken, lemon | 12
teriyaki | Chicken rice bowl | Glazed, over rice | 14
= Sweet
cup/matcha | Matcha ice cream | Two scoops | 7
= To drink
beer | Japanese lager | Cold | 8
tea/green | Green tea | Hot | 3.5
soda/green | Melon soda | Very green | 5
wine_white | Cold sake | By the cup | 10`,

    poke: `
= Bowls
!poke | {N} bowl | Tuna, avocado, cucumber, rice | 17.5
poke | Salmon bowl | Sesame, edamame, seaweed | 17.5
poke | Spicy tuna bowl | Chili mayo, crisp onions | 18
poke | Half and half | Tuna and salmon, extra ginger | 19
teriyaki | Chicken over rice | For whoever doesn't do raw | 15
= Beside it
soup/miso | Miso soup | Hot | 4
salad | Seaweed and greens | Cucumber, sesame | 7
= Sweet
mango | Mango and coconut | With rice | 7.5
= To drink
juice/guava | Passion guava juice | Cold | 5
juice/mango | Mango juice | Cold | 5
soda/tea | Iced tea | Unsweetened | 4
soda | Cola | Cold | 3.5`,

    korean: `
= Bowls and plates
!teriyaki | {N} chicken bowl | Sweet soy, sesame, over rice | 17.5
chicken | Korean fried chicken | Twice fried, garlic, chili | 18
friedrice | Kimchi fried rice | Egg, scallion | 16
noodles | Japchae | Noodles, sesame, vegetables | 16
hotpot/spicy | Soft tofu stew | Still boiling when it comes | 18
dumplings | Mandu | Steamed, pork and chives | 12
= To drink
beer | Lager | Cold | 7.5
tea | Barley tea | Hot, a whole pot | 3.5
soda/lemon | Citron soda | Yuja, bubbles | 5
wine_white | Rice wine | Cold, a small glass | 9`,

    chinese: `
= To start
springrolls | Spring rolls | Crisp, sweet chili | 9
soup/pepper | Hot and sour soup | Tofu, egg, black vinegar | 9
dumplings | Pork dumplings | Steamed, ginger vinegar | 13
= Mains
!noodles | {N} noodles | Wok fried, greens, scallion | 17
friedrice | Yangzhou fried rice | Egg, shrimp, peas | 17
chicken | Salt and pepper chicken | Chilies, garlic | 19
teriyaki | Honey chicken on rice | Glazed | 18
hotpot/spicy | Sichuan hot pot | For one, still boiling | 26
= Sweet
mango | Mango pudding | Coconut milk | 8
= Tea and other drinks
tea/green | Jasmine tea | A pot | 4
tea/oolong | Tieguanyin | Oolong, a pot | 6
beer | Lager | Cold | 8
soda | Cola | Cold | 3.5`,

    dumpling: `
= From the steamer
!dumplings | {N} soup dumplings | Pork, broth inside, careful | 15.5
dumplings | Crab and pork | The same, richer | 19
dumplings | Chicken and corn | Thin skins | 15
= Wok and pot
noodles | Scallion noodles | Soy, fried scallions | 13
noodles | Spicy noodles | Chili oil, greens | 14
friedrice | Shrimp fried rice | Egg, scallion | 16
= Beside it
soup/pepper | Hot and sour soup | A bowl | 10
springrolls | Shrimp rolls | Crisp | 10
= Sweet
mango | Mango bowl | Coconut, sago | 8
= To drink
tea/green | Jasmine tea | A pot | 4
boba | Milk tea | With pearls | 6.5
beer | Lager | Cold | 7.5
soda/lemon | Kumquat lemonade | Cold | 5.5`,

    hotpot: `
= Your own pot
!hotpot/spicy | {N} spicy pot | Sichuan pepper, beef, tofu | 32
hotpot | Bone broth pot | Mild, white, long cooked | 30
hotpot/tomato | Tomato pot | Bright, a little sweet | 30
hotpot | Mushroom pot | Six kinds, no meat | 28
= Meanwhile
springrolls | Spring rolls | Crisp | 9
dumplings | Dumplings | Steamed | 13
noodles | Hand-pulled noodles | Tossed in scallion oil | 14
friedrice | Egg fried rice | Plain is good | 12
= To drink
juice/red | Sour plum drink | Cools everything | 5
juice/cream | Soy milk | Cold | 4.5
beer | Lager | Cold | 8
tea/green | Jasmine tea | A pot | 4`,

    vietnamese: `
= To start
springrolls | Chả giò | Crisp rolls, herbs | 9.5
salad | Green salad | Cucumber, tomato, lime | 11
= Phở
!pho | {N} phở | Beef, broth from yesterday, herbs | 17
pho | Phở gà | Chicken, ginger | 16
pho/spicy | Bún bò Huế | Lemongrass, chili | 18
= Rice, noodles, bread
teriyaki | Grilled chicken on rice | Lemongrass | 17
noodles | Mì xào | Wok noodles, vegetables | 17
friedrice | Cơm chiên | Fried rice, egg | 15
sandwich | Bánh mì | Pork, pickles, cilantro | 12
= Sweet
mango | Chè | Mango, coconut milk | 7
= To drink
iced/viet | Cà phê sữa đá | Strong coffee, condensed milk, ice | 6
beer | Lager | Over ice, if you like | 7.5
soda/lemon | Lime soda | Salted or sweet | 5
tea/green | Jasmine tea | Hot | 3.5`,

    thai: `
= To start
springrolls | Crisp rolls | Glass noodles, plum sauce | 9
soup | Tom yum | Shrimp, lemongrass, lime | 11
salad | Cucumber salad | Tomato, chili, lime | 10
= Noodles and rice
!padthai | {N} pad thai | Rice noodles, tamarind, peanuts, lime | 18
noodles | Pad see ew | Noodles, soy, greens | 17.5
friedrice | Thai fried rice | Egg, tomato, basil | 17
= Curries, with rice
curry/green | Green curry | Thai basil, coconut | 18
curry/red | Red curry | Bamboo, coconut | 18
curry/yellow | Yellow curry | Potatoes, mild | 17.5
curry/brown | Massaman | Beef, peanuts, slow | 20
= Sweet
mango | Mango sticky rice | Coconut cream, warm rice | 9.5
= To drink
iced/thai | Thai iced tea | Orange, sweet, milky | 5
beer | Lager | Cold | 7.5
soda/lemon | Limeade | Sharp | 4.5
tea/green | Jasmine tea | Hot | 3.5`,

    asian: `
= To share
springrolls | Spring rolls | Crisp, two sauces | 11
dumplings | Pork dumplings | Steamed | 14
soup/pepper | Hot and sour soup | Black vinegar | 10
= Mains
!noodles | {N} noodles | Wok fried, greens, chili | 19
padthai | Pad thai | Tamarind, peanuts | 19
curry/red | Red curry | Coconut, basil, rice | 21
teriyaki | Chicken teriyaki | Over rice | 18
friedrice | Fried rice | Egg, shrimp | 18
ramen/miso | Miso ramen | Soft egg | 18
= Sweet
mango | Mango sticky rice | Coconut | 10
= To drink
beer | Lager | Cold | 8
cocktail/lime | Lychee cooler | Vodka, lime | 14
wine_white | Riesling | Good with chili | 13
tea/green | Jasmine tea | A pot | 4.5
soda | Cola | Cold | 3.75`,

    salad: `
= Salads
!salad | {N} salad | Greens, tomato, cucumber, feta | 14.5
salad | Garden salad | The plain, good one | 12.5
salad | Harvest salad | Seeds, feta, lemon dressing | 14.5
= Also good for you
wrap | Chicken wrap | Greens, garlic sauce | 14
sandwich | Turkey sandwich | Lettuce, tomato, cheddar | 13.5
poke | Tuna grain bowl | Avocado, cucumber | 17
soup | Tomato soup | With bread | 8
soup/lentil | Lentil soup | Cumin, lemon | 8
= To drink
juice/green | Green juice | Apple, kale, ginger | 9
juice | Orange juice | Pressed | 6
soda/tea | Iced tea | Unsweetened | 4
soda/lemon | Lemonade | Less sugar than you fear | 4.5`,

    soup: `
= Soups, with bread
!soup | {N} tomato soup | Roasted, a little cream | 9.5
soup/cream | Clam chowder | Potatoes, thyme | 11
soup/lentil | Red lentil | Cumin, lemon | 9.5
soup/green | Split pea | Smoked ham | 9.5
soup/pepper | Beef and barley | Thick enough to stand in | 11
= Beside it
sandwich | Half a club | Turkey, bacon, tomato | 9
salad | Side salad | Cucumber, tomato, feta | 8
= Sweet
muffin | Blueberry muffin | Baked today | 4.25
= To drink
+soft
mug | Coffee | Hot | 3.25`,

    juice: `
= Pressed today
!juice/green | {N} green | Apple, kale, cucumber, ginger | 9.5
juice | Orange | Oranges, nothing else | 8
juice/carrot | Carrot and ginger | With a bite | 9
juice/red | Beet and berry | Stains, worth it | 9.5
= Blended
juice/mango | Mango smoothie | Banana, pineapple | 9
juice/berry | Berry smoothie | Oat milk, honey | 9
juice/pink | Strawberry smoothie | The one everybody gets | 8.75
juice/cream | Banana and almond | Dates, oat milk | 9
= To eat
muffin | Blueberry muffin | Bran in it, somewhere | 4.5
mango | Mango bowl | Coconut, rice | 9
bagel | Bagel and cream cheese | Toasted | 5.5`,

    icecream: `
= Two scoops, in a cone
!cone | {N} vanilla | Cream from Whidbey Island | 7.25
cone/choc | Dark chocolate | Almost too much | 7.25
cone/berry | Strawberry | Skagit berries | 7.25
cone/mint | Mint chip | Green, as it should be | 7.25
cone/pistachio | Pistachio | Roasted here | 7.75
cone/coffee | Coffee | From the roaster down the street | 7.25
cone/lavender | Honey lavender | From Sequim | 7.5
= In a cup
cup | Vanilla and chocolate | Undecided, and happy | 6.75
cup/berry | Berry cup | Strawberry and cream | 6.75
cup/lemon | Lemon sorbet | No milk at all | 6.75
= Also
cake | Chocolate cake | A slice | 7.5
mug | Coffee | To warm up again | 3.5
soda/lemon | Lemonade | Cold | 4.5`,

    gelato: `
= Gelato, coni e coppe
!cone/pistachio | {N} pistachio | From Bronte | 7.5
cone | Fior di latte | Milk, sugar, patience | 7
cone/choc | Cioccolato | Dark | 7
cone/berry | Fragola | Strawberry | 7
cone/mango | Mango | Fruit and water | 7
= In coppa
cup/coffee | Caffè | Espresso in the cream | 7
cup/lemon | Limone | Sharp | 6.75
cup/mint | Menta | With chocolate | 7
= Caffè
espresso | Espresso | Short | 3.5
latte | Cappuccino | At any hour | 5
iced | Iced latte | Over ice | 5.5
cake | Torta al cioccolato | A slice | 8`,

    dessert: `
= Bowls
!mango | {N} mango bowl | Mango, coconut milk, sticky rice | 10.5
mango | Mango pomelo sago | The one from Hong Kong | 9.5
cup/matcha | Matcha sundae | Two scoops, green | 9
cup/mango | Mango ice | Two scoops | 8
= Plates
cake | Chocolate cake | Tall | 9
cheesecake | Cheesecake | Baked, plain | 9
pancakes | Pancakes | Butter, syrup | 14
= To drink
boba | Milk tea | With pearls | 6.5
boba/mango | Mango green tea | Real fruit | 6.75
boba/taro | Taro milk | Purple | 6.75
tea/green | Jasmine tea | Hot | 4
latte/matcha | Matcha latte | Hot | 6.25`,

    choco: `
= Chocolate
!cake | {N} chocolate cake | Four layers, dark | 9.5
croissant | Chocolate croissant | Two bars inside | 5.5
donut/choc | Chocolate doughnut | Dipped twice | 4
cone/choc | Chocolate cone | Two scoops | 6.5
= Not chocolate
cheesecake | Cheesecake | Baked, plain | 9
muffin | Blueberry muffin | Baked today | 4.5
= Cups
latte/cocoa | Hot chocolate | Thick enough to stand in | 6
latte/mocha | Mocha | Espresso and chocolate | 6.25
latte | Latte | Double shot | 5.5
tea | Pot of tea | Black, with milk | 4.75
wine_red | Glass of red | It goes with chocolate | 12`,

    cheese: `
= Warm
!sandwich | {N} grilled cheese | Toasted in butter, cut in two | 13
soup | Tomato soup | A swirl of cream | 8.5
= Cold
tapas | Cheese board | Five cheeses, nuts, fruit | 19
salad | Green salad | Apple, walnuts, more cheese | 12
bagel | Bagel and cream cheese | Toasted, a thick layer | 5.5
= Sweet
cheesecake | Cheesecake | Of course | 8.5
cake | Chocolate cake | For those who have had enough cheese | 8
= To drink
soda/lemon | Lemonade | Cold | 4.25
beer/cider | Dry cider | Pressed east of the mountains | 8
wine_white | Glass of white | Crisp | 12`,

    vietcoffee: `
= Coffee
!iced/viet | {N} iced coffee | Dark roast through a slow filter, condensed milk | 6.25
latte | The same, hot | Condensed milk at the bottom: stir | 5.75
espresso | Black and short | Strong | 4.5
iced/black | Black over ice | A little sugar or none | 5.25
= Not coffee
latte/matcha | Matcha latte | Whisked to order | 6.25
boba/taro | Taro milk tea | Purple, with pearls | 6.75
juice/pink | Guava and lime | Pressed | 6.5
tea/green | Lotus tea | A pot of it | 4.75
= To eat
sandwich | Bánh mì | Pork, pickled carrot, cilantro | 10
springrolls | Fried rolls | Four, with a dip | 8.5
croissant | Butter croissant | Baked this morning | 4.75`,

    cinnamon: `
= Rolls and more
!cinnamon | {N} cinnamon roll | Warm, a lot of icing | 6.5
donut | Glazed doughnut | If the roll is too much | 3.75
muffin | Blueberry muffin | Baked today | 4.25
croissant | Croissant | Butter | 4.5
= To drink
mug | Coffee | You will need it | 3.5
latte | Latte | Double shot | 5.25
latte/cocoa | Hot chocolate | On top of all that | 4.75
soda/lemon | Lemonade | Cold | 4.25`,

    pretzel: `
= Pretzels
!pretzel | {N} pretzel | Rolled here, butter, coarse salt | 5.75
pretzel | Plain pretzel | No butter, still warm | 5.25
hotdog | Hot dog | Mustard, soft bun | 7
donut | Glazed ring | Sweet, for after | 4
= To drink
soda/lemon | Lemonade | Squeezed, over ice | 4.75
soda/pink | Strawberry lemonade | Pink | 5.25
soda | Cola | Cold | 3.75
soda/tea | Iced tea | Unsweetened | 3.75`,

    pub: `
= To share, or not
pretzel | Soft pretzel | Coarse salt, mustard | 11
soup/cream | Clam chowder | Bread on the side | 11
salad | House salad | Tomato, cucumber, feta | 12
= Plates
!burger | {N} burger | Cheddar, onions, fries | 18.5
burger | Bacon burger | Smoked bacon, fries | 20
fishchips | Fish and chips | Cod, ale batter | 21
sandwich | Pub club | Turkey, bacon, toast | 17
chicken | Fried chicken | Hot, or honey, and fries | 16
= On tap
beer/amber | Pale ale | Yakima hops | 8
beer | Pilsner | Brewed two towns over | 7.5
beer/stout | Oatmeal stout | Dark, soft | 8.5
beer/cider | Dry cider | Wenatchee apples | 8
= Off the shelf
cocktail | Old fashioned | Bourbon, orange peel | 14
cocktail/lime | Gimlet | Gin, lime | 13
wine_red | House red | By the glass | 11
soda | Cola | For the driver | 3.75`,

    brewery: `
= On tap
!beer/amber | {N} IPA | Yakima hops, orange peel | 8.5
beer | Pilsner | Pale, dry | 7.5
beer/wheat | Hefeweizen | Cloudy, banana, clove | 8
beer/stout | Stout | Coffee and dark bread | 8.5
beer/cider | Dry cider | Wenatchee apples | 8
= With it
burger | Taproom burger | Cheddar, fries | 17.5
chicken | Fried chicken | With fries | 16
pizza | Margherita | From the oven by the door | 18
pretzel | Soft pretzel | Coarse salt, mustard | 10
salad | House salad | So the table looks healthy | 12
= No beer
soda/ginger | Ginger beer | Not beer | 5
soda | Cola | Cold | 3.75
wine_red | Red wine | One glass, for a friend | 11`,

    irish: `
= To start
soup/green | Leek and potato soup | Brown bread | 9.5
pretzel | Soft pretzel | Mustard | 10
salad | House salad | Tomato, cucumber, feta | 12
= Plates
!fishchips | {N} fish and chips | Cod, stout batter | 21
burger | Dublin burger | Irish cheddar, fries | 18.5
eggs | Full breakfast | Eggs, bacon, toast, any time | 17
steak | Steak | Potatoes, greens | 34
= The bar
beer/stout | Stout | Poured twice, waited for | 9
beer/amber | Red ale | Malty | 8.5
beer/cider | Cider | Dry | 8.5
cocktail | Whiskey on ice | Pot still | 13
soda | Cola | Cold | 3.75`,

    british: `
= Starters
soup | Tomato soup | Buttered toast | 9
soup/green | Pea and ham soup | Thick | 9.5
= Proper food
!fishchips | {N} fish and chips | Cod, malt vinegar | 21
eggs | Full English | Eggs, bacon, toast, potatoes | 18
burger | Pub burger | Cheddar, chips | 18
curry | Chicken tikka masala | As British as it gets | 20
sandwich | Ham and cheddar | Pickle, tomato | 15
= Pudding
cake | Chocolate cake | With a pot of tea | 8.5
= To drink
tea | Pot of tea | Milk in, or milk after | 4.5
beer/amber | Best bitter | Cellar cool | 8.5
beer/stout | Porter | Dark | 8.5
beer/cider | Cider | Dry | 8
soda/lemon | Lemonade | Cloudy | 4.5`,

    lounge: `
= Cocktails
!cocktail | {N} old fashioned | Bourbon, bitters, orange peel | 17
cocktail/red | Negroni | Gin, vermouth, bitter | 16
cocktail/lime | Daiquiri | Rum, lime, sugar | 15
cocktail/orange | Paper plane | Bourbon, amaro, lemon | 17
cocktail/pink | Clover club | Gin, raspberry | 16
= By the glass
wine_red | Syrah | Walla Walla | 16
wine_white | Chardonnay | Columbia Valley | 15
beer | Pilsner | Cold | 8
= Small plates
tapas | Cheese and cured meat | Olives, bread | 24
hummus | Hummus | Warm pita | 13
burger | Late burger | Fries, cheddar | 21
= Sweet
cake | Chocolate cake | One slice, two forks | 13
espresso | Espresso | To stay awake | 4.5`,

    wine: `
= Red
!wine_red | {N} red | Syrah and cabernet, Red Mountain | 16
wine_red | Pinot noir | Willamette Valley | 16
wine_red | Merlot | Walla Walla | 15
= White
wine_white | Riesling | Yakima, dry | 13
wine_white | Chardonnay | Columbia Valley, some oak | 15
wine_white | Pinot gris | Crisp | 13
= With it
tapas | Cheese and cured meat | Olives, bread, honey | 25
hummus | Hummus | Warm pita | 12
salad | Green salad | Tomato, cucumber, feta | 14
soup | Tomato soup | Bread | 11
= Sweet, and without
cake | Chocolate cake | Good with the syrah | 12
soda/clear | Sparkling water | Lime | 4.5
espresso | Espresso | Short | 4`,

    american: `
= To start
soup/cream | Clam chowder | Bread on the side | 13
salad | House salad | Tomato, cucumber, feta | 14
tapas | Board for the table | Cheese, cured meat, olives | 23
= Mains
!burger | {N} burger | Aged cheddar, house sauce, fries | 21
steak | New York strip | Potatoes, greens | 48
salmon | Grilled salmon | Lemon, vegetables | 34
chicken | Fried chicken | Buttermilk, honey, fries | 24
pasta | Spaghetti pomodoro | Tomato, basil | 22
sandwich | Turkey club | Toasted, bacon | 19
= Sweet
cake | Chocolate cake | Tall enough to share | 12
cheesecake | Cheesecake | Plain, as it should be | 12
= Drinks
cocktail | Old fashioned | Bourbon, orange peel | 16
cocktail/lime | Margarita | Tequila, lime | 15
+wine
beer/amber | Pale ale | On tap | 8.5
+soft`,

    hall: `
= Pick a counter
!noodles | {N} noodles | Wok fried, greens | 15
teriyaki | Chicken teriyaki | Over rice | 15
tacos | Three tacos | Onion, cilantro | 14
pizza | Margherita | From the stone | 15
burger | Cheeseburger | With fries | 14
curry | Tikka masala | Rice, naan | 16
dumplings | Dumplings | Steamed | 13
= Light
salad | Green salad | Tomato, cucumber, feta | 11
soup | Tomato soup | Bread | 8
= Sweet
cone | Vanilla cone | Two scoops | 6
donut/choc | Chocolate doughnut | One | 3.75
= To drink
boba | Milk tea | With pearls | 6.25
+soft`
  };

  // ---- the counters and restaurants of the mall, by what its plan calls them (37_mall.js): the dishes they are known for, prices where they can be found, about what is usual elsewhere (guess: they are ours). Written as in 37_likeness.js: eat
  const HALL = {
    cinnabon: { serve: 'counter', kitchen: ['cinnamon'], print: 'scoop', music: 'grill', loud: 1.1, guess: 1, menu: ['= Rolls', '!cinnamon | Classic Roll | Warm, under cream frosting | 5.49', 'cinnamon | Small Roll | The same, half the size | 4.29', '= Soft serve', 'cone/vanilla | Vanilla Soft Serve | In a cone | 4.99', 'cup | Soft Serve with Cinnamon Roll | Warm pieces, cold vanilla | 6.99', '= Drinks', 'mug | Coffee | Small or large | 3.29', 'latte/mocha | Mocha | With whipped cream | 5.29', 'iced | Frozen Mocha | Blended with ice | 5.99', 'soda/lemon | Lemonade | Over ice | 3.99'] },
    auntie_annes: { serve: 'counter', kitchen: ['pretzel'], print: 'scoop', music: 'grill', loud: 1.1, guess: 1, menu: ['= Pretzels', '!pretzel | Original Pretzel | Butter and salt | 5.49', 'pretzel | Cinnamon Sugar Pretzel | Dipped while it is warm | 5.49', 'bites | Pretzel Nuggets | A cup of small ones | 6.49', 'hotdog | Pretzel Dog | A sausage in pretzel dough | 6.29', '= Drinks', 'soda/lemon | Lemonade | The classic | 4.59', 'soda/pink | Strawberry Lemonade | With crushed ice | 5.29', 'soda/tea | Iced Tea | Not too sweet | 3.79', 'soda | Cola | Tall, over ice | 3.79'] },
    wetzels: { serve: 'counter', kitchen: ['pretzel'], print: 'scoop', music: 'grill', loud: 1.1, guess: 1, menu: ['= Pretzels', '!pretzel | Original Pretzel with Butter & Salt | Soft, hot, buttery | 5.19', 'pretzel | Cinnamon Pretzel | Rolled in cinnamon sugar | 5.49', 'bites | Pretzel Bites | A cup of them, salted | 6.79', 'hotdog | Hot Dog in Pretzel Dough | Baked in one piece | 6.99', '= Drinks', 'soda/lemon | Fresh Lemonade | Sour and sweet | 4.79', 'soda/pink | Strawberry Lemonade | With crushed ice | 5.29', 'soda | Cola | Tall, over ice | 3.79'] },
    ben_jerrys: { serve: 'counter', kitchen: ['icecream'], print: 'scoop', music: 'grill', loud: 1.1, guess: 1, menu: ['= Ice cream', '!cone/choc | Large, Three Scoops | Pick three flavors | 9.75', 'cone/berry | Regular, Two Scoops | In a waffle cone | 8.25', 'cup/mint | Small, One Scoop | In a cup | 6.5', 'cup | Sundae | Hot fudge, whipped cream | 10.5', '= To drink', 'juice/cream | Milkshake | Any flavor you like | 9.95', 'juice/pink | Strawberry Smoothie | Fruit and sorbet | 8.95', 'water | Water | Cold | 2.5'] },
    starbucks: { serve: 'counter', kitchen: ['coffee'], print: 'cafe', music: 'cafe', loud: 1.1, menu: ['= Hot', '!latte | Caffè Latte (grande) | Espresso and steamed milk | 5.25', 'latte | Caramel Macchiato (grande) | Vanilla milk, espresso, caramel | 5.95', 'latte/mocha | Caffè Mocha (grande) | With chocolate | 5.95', 'mug | Brewed Coffee | Dark or light | 3.45', 'tea/green | Green Tea | Two bags in the tall one | 3.75', '= Cold', 'iced | Iced Caramel Macchiato (grande) | The cold, layered version | 5.95', 'iced/black | Cold Brew | Slow and strong | 4.95', 'soda/pink | Strawberry Lemonade | Over ice | 5.25', '= Bakery', 'croissant | Butter Croissant | Warmed up, if you like | 3.95', 'muffin | Blueberry Muffin | With a sugar crust | 3.95', 'bagel | Bagel with Cream Cheese | Toasted | 4.45'] },
    happy_lemon: { serve: 'counter', kitchen: ['boba'], print: 'cafe', music: 'cafe', loud: 1.0, guess: 1, menu: ['= Fresh lemon', '!soda/tea | Freshly Squeezed Lemon Black Tea | A whole lemon, shaken over ice | 7.70', 'soda/lemon | Freshly Squeezed Lemon Green Tea | The same with green tea | 7.70', '= Milk tea', 'boba | Boba Milk Tea | With pearls | 7.49', 'boba/brown | Brown Sugar Fresh Milk with Boba | Dark syrup down the sides | 7.75', 'boba/taro | Taro Milk Tea | Purple and creamy | 7.49', '= Salted cheese', 'soda/green | Green Tea with Salted Cheese | A thick salty foam on top | 7.25', 'iced/thai | Black Tea with Salted Cheese | Sip it through the foam | 7.25'] },
    lady_m: { serve: 'counter', kitchen: ['dessert'], print: 'cafe', music: 'cafe', loud: 0.8, guess: 1, menu: ['= Crêpe cakes by the slice', '!crepecake | Signature Mille Crêpes | Twenty thin crêpes, light cream between them | 12', 'crepecake/matcha | Green Tea Mille Crêpes | Matcha, a little bitter | 12', 'crepecake/choc | Chocolate Mille Crêpes | Dark, with cocoa cream | 12', 'crepecake/rose | Rose Mille Crêpes | Rose water in the cream | 12', '= Tea', 'tea | Earl Grey | A pot for one | 7', 'tea/green | Sencha | Light and grassy | 7', 'tea/red | Rose Tea | With petals | 7', '= Coffee', 'latte | Latte | Steamed milk | 6', 'mug | Coffee | Black | 5'] },
    beechers: { serve: 'counter', kitchen: ['cheese'], print: 'cafe', music: 'cafe', loud: 1.1, menu: ['= Warm', '!mac | Mac & Cheese, large | Penne in cheese sauce, baked | 12.69', 'mac | Mac & Cheese, small | The small cup | 6.49', 'sandwich | Grilled Cheese | Two kinds of cheese, tomato, basil | 10.59', 'sandwich | Kimchi Melt | Grilled cheese with kimchi | 8.49', 'pasta/meat | Cheese Curd Lasagna | Layered pasta with curds | 8.99', '= And', 'soup | Tomato Soup | Good for dipping | 6.49', 'salad | Green Salad with Cheese | From the cold shelf | 9.99', '= To drink', 'soda/lemon | Ginger Rosemary Lemonade | Sharp and cold | 4.75', 'water | Water | Cold | 2.5'] },
    caffe_vita: { serve: 'counter', kitchen: ['coffee'], print: 'cafe', music: 'cafe', loud: 1, guess: 1, menu: ['= Espresso', '!latte | Caffè Latte | Double shot, steamed milk | 5.25', 'latte | Cappuccino | More foam, less milk | 5', 'latte/mocha | Caffè Mocha | With chocolate | 5.95', 'espresso | Macchiato | Espresso, a spot of milk | 4', 'mug | Americano | Espresso and hot water | 4', '= More', 'mug | Drip Coffee | Small or large | 3.75', 'iced/black | Cold Brew | Slow and strong | 5', 'latte/cocoa | Hot Chocolate | Dark, whipped cream | 4.75', 'soda/lemon | Ginger Rosemary Lemonade | Over ice | 4.75', 'croissant | Butter Croissant | Flaky | 4.25', 'muffin | Blueberry Muffin | One, large | 4.25'] },
    panda_express: { serve: 'counter', kitchen: ['chinese'], print: 'grill', music: 'grill', loud: 1.1, menu: ['= Plates', '!orangechicken | Plate with Orange Chicken | Two dishes and a side | 13.15', 'orangechicken/beef | Bowl with Broccoli Beef | One dish and a side | 11.25', 'teriyaki | Bigger Plate with Grilled Chicken | Three dishes and a side | 15', '= On the side', 'friedrice | Fried Rice | Egg, peas, carrots | 5.4', 'noodles | Chow Mein | Cabbage, onions, celery | 5.4', 'springrolls | Vegetable Spring Rolls | Two, crisp | 2.5', '= Drinks', 'soda | Cola | Tall, over ice | 3.2', 'soda/lemon | Lemonade | Over ice | 3.2', 'soda/tea | Iced Tea | Black, unsweetened | 3.2'] },
    jamba: { serve: 'counter', kitchen: ['juice'], print: 'scoop', music: 'grill', loud: 1.1, menu: ['= Smoothies', '!juice/mango | Mango Passion Fruit Smoothie | Thick and cold | 7.49', 'juice/pink | Strawberry Banana Smoothie | The mild one | 7.49', 'juice/berry | Raspberry Orange Smoothie | A little sour | 7.49', 'juice/green | Plant-Based Smoothie | No milk in it | 8.29', '= Bowls', 'cup/berry | Açaí Bowl | Frozen açaí with granola and fruit | 9.49', '= Juice', 'juice | Orange Juice | Nothing but oranges | 6.49'] },
    mochinut: { serve: 'counter', kitchen: ['donut'], print: 'scoop', music: 'grill', loud: 1.1, guess: 1, menu: ['= Donuts', '!mochidonut/pink | Strawberry Mochi Donut | Eight soft balls in a ring | 3.95', 'mochidonut/choc | Chocolate Mochi Donut | Dark glaze | 3.95', 'mochidonut/sesame | Black Sesame Mochi Donut | White glaze, seeds | 3.95', 'mochidonut/taro | Taro Mochi Donut | Purple, not too sweet | 3.95', '= Rice flour dogs', 'corndog | Original Corn Dog | Crisp outside, chewy inside | 6.5', 'corndog/hot | Spicy Corn Dog | Rolled in hot crumbs | 7.5', '= To drink', 'boba/taro | Taro Milk Tea | With pearls | 6.5', 'boba/brown | Brown Sugar Milk | With warm pearls | 6.95', 'iced/thai | Thai Iced Tea | Orange and creamy | 6.25'] },
    yezi_coconut_dessert: { serve: 'counter', kitchen: ['dessert'], print: 'scoop', music: 'cafe', loud: 0.9, menu: ['= Coconut in a jar', '!coconutjar/mango | Mango Mochi Coconut | Coconut jelly, mango, soft mochi | 13.2', 'coconutjar | Tiramisu Coconut | Coffee, cocoa and cream | 14.3', 'coconutjar/berry | Strawberry Coconut | Coconut jelly and strawberries | 13.2', 'coconutjar/sesame | Black Sesame Coconut | Roasted sesame under the jelly | 13.2', 'coconutjar/taro | Taro Coconut | Purple and creamy | 13.2', '= To drink', 'boba | Coconut Milk Tea | With pearls | 7.5', 'tea/oolong | Peach Oolong Coconut | Tea, coconut water | 7.9', 'boba/matcha | Matcha Coconut | With coconut milk | 7.9'] },
    moto_pizza: { serve: 'counter', kitchen: ['pizza'], print: 'grill', music: 'grill', loud: 1.2, guess: 1, menu: ['= Square pizza', '!squarepizza/pork | Pork Belly and Sausage | Thick, with a dark edge of cheese | 16.9', 'squarepizza | Pepperoni | Little cups of it | 15.9', 'squarepizza/white | Dungeness Crab | White sauce, lemon | 22.9', 'pizza | Tomato and Mozzarella | The plain one | 14.9', '= Sweet', 'cone/vanilla | Soft Serve | In a cone | 5.9', '= Drinks', 'soda | Cola | Cold | 3.5', 'soda/lemon | Calamansi Lemonade | Sour and sweet | 4.5', 'water | Water | Cold | 2.5'] },
    taco_del_mar: { serve: 'counter', kitchen: ['mexican'], print: 'cantina', music: 'pub', loud: 1.1, menu: ['= Burritos', '!burrito | Burrito | Large, rolled to order | 13.5', 'burrito | Small Burrito | The small size | 11.1', 'burrito | Wet Burrito | Sauced and cheese-topped | 16.2', '= Tacos', 'tacos | Two Fish Tacos | Crisp fish, soft tortillas | 14.1', 'tacos | Two Chicken Tacos | Salsa, cabbage | 12.6', '= On the side', 'guac | Chips and Guacamole | For two | 6.5', 'salad | Taco Salad | In a crisp shell | 13.5', '= Drinks', 'soda | Cola | Tall, over ice | 3.5', 'soda/lemon | Lemonade | Over ice | 3.5'] },
    me_crepe: { serve: 'counter', kitchen: ['chinese'], print: 'grill', music: 'grill', loud: 1, guess: 1, menu: ['= Crêpes from the griddle', '!jianbing | Barbecue Pork Crêpe | Egg, sesame, a crisp cracker | 14.5', 'jianbing | Beef and Cheese Crêpe | With scallions | 15.5', 'jianbing | Lamb Crêpe | Cumin and chili | 15.5', 'jianbing | Plain Crêpe | Egg, scallions, bean sauce | 11.5', '= To drink', 'tea | Jasmine Tea | Hot | 3.5', 'soda/tea | Iced Lemon Tea | Not too sweet | 4.5', 'boba | Milk Tea | With pearls | 6.25'] },
    chicha_san_chen: { serve: 'counter', kitchen: ['boba'], print: 'cafe', music: 'cafe', loud: 0.9, guess: 1, menu: ['= Milk tea', '!boba | Bubble Milk Tea | With chewy pearls | 7.25', 'boba/brown | Brown Sugar Milk Tea | With warm pearls | 7.75', 'boba/taro | Taro Milk | Purple and creamy | 7.75', '= Tea', 'tea/oolong | Dong Ding Oolong | Roasted, deep | 5.95', 'tea/green | Honey Osmanthus Green Tea | Flowers and honey | 6.95', 'boba/passion | Passion Fruit Green Tea | With jelly | 7.25', 'tea | Black Tea | Hot or cold | 5.5'] },
    nordstrom_ebar: { serve: 'counter', kitchen: ['coffee'], print: 'cafe', music: 'cafe', loud: 1, menu: ['= Coffee', '!latte | Latte | Espresso and steamed milk | 5.15', 'latte | Cappuccino | More foam, less milk | 5.15', 'latte | Honey Almond Latte | Latte with honey and almond | 6', 'latte/mocha | Italian Mocha | Chocolate and espresso | 6.75', 'latte/mocha | Salted Caramel Mocha | A little salt on top | 7.25', 'mug | Americano | Espresso and hot water | 4', '= Cold', 'iced/black | Cold Brew | Slow and strong | 4.6', 'soda/pink | Strawberry Lemonade | Over ice | 5.75', 'soda/lemon | Coconut Lime Cooler | Sour and cold | 5.75', '= Smoothies', 'juice/mango | Mango Citrus | Mango, orange, lime | 7.95', 'juice/pink | Strawberry and Banana | Thick | 7.95'] },
    woods_coffee: { serve: 'counter', kitchen: ['coffee'], print: 'cafe', music: 'cafe', loud: 0.9, guess: 1, menu: ['= Coffee', '!latte | Vanilla Latte | Double shot, vanilla | 5.75', 'latte/mocha | Mocha | Whipped cream on top | 5.95', 'mug | House Coffee | Small or large | 3.5', 'iced | Iced Latte | Over ice | 5.75', 'iced/black | Cold Brew | Slow and strong | 4.95', '= From the bakery', 'muffin | Pumpkin Muffin | With coarse sugar | 4.25', 'croissant | Butter Croissant | Warmed up, if you like | 4.25', 'sandwich | Grilled Cheese | Cheddar on thick bread | 8.95', 'bagel | Bagel with Cream Cheese | Toasted | 4.75'] },
    joe_the_juice: { serve: 'counter', kitchen: ['juice'], print: 'cafe', music: 'lounge', loud: 1.2, guess: 1, menu: ['= Sandwiches', '!sandwich | Tuna and Avocado Sandwich | Tomato, pesto, thin rye bread | 13', 'sandwich | Spicy Tuna Sandwich | The hot one | 13', 'sandwich | Steak Sandwich | With pickles | 14.5', '= Juices and shakes', 'juice/pink | Strawberry and Banana Shake | With milk | 12', 'juice/green | Green Juice | Apple, spinach, avocado | 11', 'juice/carrot | Carrot and Ginger Juice | With apple | 11', '= Coffee', 'latte | Latte | Double shot | 5.75', 'latte/matcha | Matcha Latte | Stone-ground | 6.5', 'croissant | Butter Croissant | Flaky | 4.5'] },
    what_the_pho: { serve: 'counter', kitchen: ['vietnamese'], print: 'lotus', music: 'orient', loud: 1.1, guess: 1, menu: ['= Pho', '!pho | Rare Steak Pho | Herbs, lime and sprouts beside it | 16.5', 'pho | Steak and Brisket Pho | Two kinds of beef | 17.5', 'pho/spicy | Spicy Beef Pho | Lemongrass and chili | 17.5', '= And', 'sandwich | Banh Mi with Grilled Pork | Pickled carrots, cilantro | 12.5', 'noodles | Vermicelli Bowl | Grilled pork, peanuts, herbs | 16.5', 'springrolls | Fried Spring Rolls | Four, with fish sauce | 8.5', '= Drinks', 'iced/viet | Vietnamese Iced Coffee | Sweet and strong | 6.25', 'tea | Jasmine Tea | A pot | 3.5', 'soda | Cola | Tall, over ice | 3.5'] },
    kizuki: { serve: 'table', kitchen: ['ramen'], print: 'izakaya', music: 'orient', loud: 1.1, menu: ['= Ramen', '!ramen | Garlic Tonkotsu | Rich pork broth, a lot of garlic | 16.5', 'ramen/shoyu | Tonkotsu Shoyu | Soy sauce, black garlic oil | 16.5', 'ramen | Yuzu Shio | Clear broth, citrus | 17', 'ramen/spicy | Super Spicy Ramen | It means it | 21', '= From the kitchen', 'dumplings | Pork Gyoza | Pan-fried | 10', 'chicken | Fried Chicken | Ginger and soy | 11', 'teriyaki | Rice Bowl with Vegetable Karaage | No meat in it | 20', 'springrolls | Shrimp Rolls | Crisp | 9', '= To drink', 'beer | Draft Beer | From Japan | 9', 'tea/green | Green Tea | Hot | 3.5', 'soda | Cola | Over ice | 3.5'] }
  };
  // cold drinks and their color, where the card says nothing of it. Taken along they come in a clear cup with a straw
  const COLD = { soda: '#2b1208', juice: '#e8932a', iced: '#6b4226', water: '#eaf2f4' };
  const second = (place, o) => o && o.id === 'vita' ? { name: 'Caffe Vita', k: 'cafe', am: 'cafe', cu: 'coffee_shop', mall: 'caffe_vita', town: place.town, x: place.x0, z: place.z0 } : null;

  // ---- which card belongs to what the map says, in the order they are asked (the more telling first)
  const BY = [['hot_pot', 'hotpot'], ['fondue', 'fondue'], ['ramen', 'ramen'], ['bubble_tea', 'boba'], ['donut', 'donut'], ['bagel', 'bagel'], ['pretzel', 'pretzel'], ['gelato', 'gelato'], ['ice_cream', 'icecream'], ['peruvian', 'peruvian'], ['brazilian', 'brazilian'], ['persian', 'persian'], ['afghan', 'afghan'], ['lebanese', 'lebanese'], ['turkish', 'turkish'], ['kebab', 'turkish'], ['greek', 'greek'],
    ['mediterranean', 'lebanese'], ['pakistani', 'indian'], ['indian', 'indian'], ['taiwanese', 'dumpling'], ['hawaiian', 'poke'], ['steak_house', 'steak'], ['sushi', 'sushi'], ['breakfast', 'breakfast'], ['brunch', 'breakfast'], ['diner', 'breakfast'], ['buffet', 'breakfast'], ['seafood', 'seafood'], ['korean', 'korean'], ['vietnamese', 'vietnamese'], ['thai', 'thai'], ['chinese', 'chinese'], ['japanese', 'japanese'], ['dessert', 'dessert'],
    ['bakery', 'bakery'], ['belgian', 'bakery'], ['french', 'french'], ['spanish', 'spanish'], ['tapas', 'spanish'], ['southwestern', 'southwest'], ['mexican', 'mexican'], ['pizza', 'pizza'], ['italian', 'italian'], ['burger', 'burger'], ['hot_dog', 'hotdog'], ['chicken', 'chicken'], ['jewish', 'deli'], ['deli', 'deli'], ['british', 'british'], ['irish', 'irish'], ['salad', 'salad'], ['sandwich', 'sandwich'], ['juice', 'juice'],
    ['coffee_shop', 'coffee'], ['tea', 'tea'], ['asian', 'asian'], ['american', 'american'], ['cafe', 'coffee']];
  // what the name gives away: for places the map says little about, or says it wrong. The first that fits counts. A list of kitchens: these, whatever the map says
  const NAMED = [[/coffeeholic/i, ['vietcoffee']], [/coffee & cone/i, ['icecream', 'coffee']], [/gaucho/i, ['steak']], [/japonessa/i, ['sushi', 'japanese']], [/chocolate lounge/i, ['choco']], [/letao/i, ['choco', 'coffee']], [/handmade cheese/i, ['cheese']], [/^c.pa. l/i, ['wine', 'french']], [/tous les jours/i, ['bakery', 'coffee']], [/semicolon/i, ['sandwich', 'coffee']], [/hot ?pot|haidilao|dolar shop|lao ma tou|yangguofu/i, 'hotpot'], [/dumpling|din tai|dough zone|xiao chi/i, 'dumpling'], [/ramen|santouka|kizuki/i, 'ramen'], [/pok[eé](?![a-z])|pokeworks/i, 'poke'], [/teriyaki/i, 'japanese'], [/gelato/i, 'gelato'], [/salt & straw|molly moon|ben & jerry|ice cream|& cone|sweet alchemy/i, 'icecream'], [/mochinut|doughnut|donut/i, 'donut'], [/bagel/i, 'bagel'], [/pretzel/i, 'pretzel'], [/cinnabon|cinnamon/i, 'cinnamon'],
    [/bakery|an'clair/i, 'bakery'], [/mango mango|hui lau/i, 'dessert'], [/thai tea|meetea/i, 'boba'], [/taproom|brewing|tapster|brewery/i, 'brewery'], [/winery|vineyard|wine bar|vovina/i, 'wine'], [/lounge|cocktail|civility|forum social|living room|^suite$/i, 'lounge'], [/food court|fresh n more/i, 'hall'], [/istanbul/i, 'turkish'], [/water grill|seastar/i, 'seafood'], [/soups/i, 'soup'], [/momiji/i, 'sushi'],
    [/andiamo|fresco|carmine|cantinetta|pasta/i, 'italian'], [/great state burger|shake shack|broiler bay/i, 'burger'], [/day break/i, 'breakfast'], [/mariposa|marketplace cafe/i, 'american']];
  const poiOf = p => p && p.poi || p || {};      // (a place one can walk into has what the map says about it in .poi)
  const like = p => { const H = HALL[p.mall || (/^nordstrom ebar$/i.test(p.name || '') ? 'nordstrom_ebar' : '')]; if (H) return H; const L = typeof LIKENESS !== 'undefined' && LIKENESS && LIKENESS.of ? LIKENESS.of(p) : null; return L && L.eat || {}; };
  function of(p) {
    p = poiOf(p); const K = (like(p).kitchen || []).filter(k => CARDS[k]); if (K.length) return K; const cu = String(p.cu || '').split(';').filter(Boolean), out = [], add = k => { if (k && !out.includes(k)) out.push(k); };
    for (const [r, k] of NAMED) if (r.test(p.name || '')) { if (Array.isArray(k)) return k.slice(); add(k); break; } for (const [t, k] of BY) if (cu.includes(t)) add(k); if (out.length) return out;
    return [p.am === 'pub' ? 'pub' : p.am === 'bar' || p.k === 'bar' ? hashStr('bar' + p.name) < 0.5 ? 'pub' : 'lounge' : p.am === 'cafe' || p.k === 'cafe' ? 'coffee' : p.am === 'ice_cream' ? 'icecream' : p.am === 'fast_food' ? 'sandwich' : p.am === 'hookah_lounge' ? 'lounge' : 'american'];
  }
  const STYLES = new Set('cafe trattoria bistro steak pub grill diner scoop izakaya lotus spice cantina taverna lounge'.split(' '));
  // how it is printed (87_print.js)
  const STYLE = { coffee: 'cafe', tea: 'cafe', bakery: 'cafe', soup: 'cafe', donut: 'scoop', bagel: 'cafe', boba: 'scoop', breakfast: 'diner', sandwich: 'grill', deli: 'diner', burger: 'grill', hotdog: 'grill', chicken: 'grill', pizza: 'trattoria', italian: 'trattoria', greek: 'taverna', turkish: 'spice', persian: 'spice', afghan: 'spice', lebanese: 'spice', indian: 'spice', french: 'bistro', spanish: 'taverna', mexican: 'cantina', southwest: 'cantina', peruvian: 'taverna', brazilian: 'steak', steak: 'steak', seafood: 'steak', fondue: 'bistro',
    japanese: 'izakaya', sushi: 'izakaya', ramen: 'izakaya', poke: 'grill', korean: 'izakaya', chinese: 'lotus', dumpling: 'lotus', hotpot: 'lotus', vietnamese: 'lotus', thai: 'lotus', asian: 'lotus', salad: 'grill', juice: 'scoop', icecream: 'scoop', gelato: 'scoop', dessert: 'scoop', choco: 'cafe', cheese: 'diner', vietcoffee: 'cafe', cinnamon: 'scoop', pretzel: 'scoop', pub: 'pub', brewery: 'pub', irish: 'pub', british: 'pub', lounge: 'lounge', wine: 'bistro', american: 'steak', hall: 'grill' };

  // ---- a name as one says it: without the town, the kind of place and the "The"; and whose it is
  const GENERIC = /^(the|a|caffe|cafe|café|restaurante|ristorante)\s+|\s+(restaurant and tapas bar|noodle|wine bar|place|teriyaki|broiler|pretzels|dumplings|restaurant|ristorante italiano|ristorante|cafe|café|coffee co|coffee house|coffee|handmade cheese|bar and grill|bar & grill|bar & restaurant|greek grill|indian grill|water grill|grill|pub & eatery|pub|taproom|kitchen|cuisine|cusine|bistro|lounge & wine bar|lounge|ltd|pizza|pizzeria|tea|gelato|chicken|bagels & coffee|bagels|juice bar|juicery|burger bar|burgers|burger|steakhouse|steak house|prime steak and sushi|steak|brewing co|homemade ice cream|hot ?pot|sushi cocina|sushi|ramen.*|poke bar|poké|poke|döner|food court|noodle|doughnuts|donuts|mexican cocina|deli market|market|and bar|iv|cocina|bar|trattoria|vineyard|atelier|dessert|roadhouse|omakase|by kashiba|bellevue|on main)$/i;
  // (and some that need no thinking about, or too much)
  const KNOWN = [[/^just pok/i, 'Just Poke'], [/^hello pok/i, 'Hello Poké'], [/^dumpling the/i, 'Dumpling the Noodle'], [/^dumpling and/i, 'Dumpling & Noodle'], [/water grill/i, 'Water Grill'], [/santouka/i, 'Santouka'], [/bird pepper/i, 'Bird Pepper'], [/^w living/i, 'Living Room'], [/^c.pa./i, 'Cépaé'], [/^dave's hot/i, 'Dave\'s'], [/^sip thai/i, 'Sip Thai'], [/^mediterranean kitchen/i, 'Mediterranean Kitchen'], [/^new york/i, 'New York Deli'], [/^chocolate lounge/i, 'Chocolate Lounge'], [/^top pot/i, 'Top Pot'], [/^din tai/i, 'Din Tai Fung'], [/^tokyo steak/i, 'Tokyo Steak House'], [/^supreme/i, 'Supreme'], [/^nordstrom market/i, 'Marketplace'], [/^the melting/i, 'Melting Pot'], [/^capital one/i, 'Capital One Café'], [/^the french/i, 'French Bakery'], [/^yezi/i, 'Yezi'], [/^chicha/i, 'CHICHA'], [/^me \+/i, 'Me + Crêpe'], [/^joe & the/i, 'Joe & The Juice']];
  const short = name => { const q0 = KNOWN.find(q => q[0].test(name)); if (q0) return q0[1]; let s = String(name).replace(/\s+[-–]\s+.*$/, '').replace(/[.,]\s*$/, '').trim(); for (let i = 0; i < 5; i++) { const q = s.replace(GENERIC, '').replace(/[.,&]\s*$/, '').trim(); if (!q || q === s || q.length < 3) break; s = q; } return s; };
  const whose = s => /['’]s?$/i.test(s) ? s : /s$/i.test(s) ? s + '’' : s + '’s';
  // how many dollar signs a kitchen's card is written for (2 unless it says so here), and what one more or less does to its prices
  const SIGNS = { steak: 3, brazilian: 3, seafood: 3, french: 3, fondue: 3, coffee: 1, tea: 1, bakery: 1, boba: 1, donut: 1, bagel: 1, juice: 1, icecream: 1, gelato: 1, pretzel: 1, cinnamon: 1, hotdog: 1, sandwich: 1, burger: 1, poke: 1, salad: 1, soup: 1, choco: 1, vietcoffee: 1 }, SIGN = [1, 0.84, 1, 1.22, 1.42];
  // how dear a place is: the good addresses more
  const DEAR = [[/steak|fogo|gaucho|seastar|ascend|daniel|howie|water grill|castilla|cantinetta|bis on|takai|omakase|mariposa|la mar/i, 1.12], [/monsoon|wild ginger|joey|earls|volterra|feast|cheesecake|melting/i, 1.05]];
  const nice = v => { const q = v < 10 ? Math.round(v * 4) / 4 : v < 30 ? Math.round(v * 2) / 2 : Math.round(v); return Math.max(2, q); };      // (what a card would say: quarters, halves, whole dollars)
  const GREEN = /araya|chay concept/i, green = s => s.replace(/\b(beef|pork|shrimp|chicken|lamb|smoked ham)\b/gi, (m, _, i) => i ? 'tofu' : 'Tofu');      // (two of them cook without meat)

  const CUPS = new Set(['coffee', 'tea', 'boba']);      // (kitchens that are for drinks)
  const PLAIN = { sushi: 'Sushi set', poke: 'Poke bowl', juice: 'Green juice', wine_red: 'House red', pasta: 'Spaghetti', hotpot: 'Hot pot for one', pizza: 'Margherita', chicken: 'Fried chicken' };      // what the dish of the house is called where it is a guest
  const taken = s => { const q = String(s).replace(/^!/, '').split('|').map(v => v.trim()), [food, c] = q[0].split('/'); return FOOD[food] && q[1] && +q[3] > 0 ? { food, tint: c && TINTS[q[0]] ? q[0] : '', name: q[1], text: q[2] || '', price: +q[3], own: false, fixed: true } : null; };      // (one line of a card: plate | name | about it | price)
  const LINES = {}; function lines(card) {      // a card taken apart: [{ name, L: [{ food, tint, name, text, price, own }] }]
    if (LINES[card]) return LINES[card]; const out = []; let sec = null; const put = t => { for (const l of t.split('\n')) { const s = l.trim(); if (!s) continue; if (s[0] === '=') { out.push(sec = { name: s.slice(1).trim(), L: [] }); continue; } if (s[0] === '+') { put(POUR[s.slice(1)]); continue; } const own = s[0] === '!', q = (own ? s.slice(1) : s).split('|').map(v => v.trim()), food = q[0].split('/')[0]; if (!FOOD[food]) throw new Error('kitchen: no plate ' + q[0]); sec.L.push({ food, tint: q[0].includes('/') ? q[0] : '', name: q[1], text: q[2], price: +q[3], own }); } };
    put(CARDS[card] || CARDS.american); return LINES[card] = out;
  }
  const MADE = new Map(); function menu(p) {
    p = poiOf(p); const id = (p.name || '') + '|' + (p.cu || '') + '|' + (p.am || '') + '|' + (p.k || '') + '|' + (p.town || '') + '|' + (p.mall || ''); if (MADE.has(id)) return MADE.get(id); const E = like(p), K = of(p), nm = short(p.name || 'House'), rnd = mulberry(1 + Math.floor(hashStr('card' + id) * 1e9)), dear = (E.dear ? SIGN[E.dear] / SIGN[SIGNS[K[0]] || 2] : (DEAR.find(d => d[0].test(p.name || '')) || [0, 1])[1]) * (0.96 + 0.10 * rnd()), out = { name: p.name || '', short: nm, kitchen: K[0], kitchens: K, style: STYLES.has(E.print) ? E.print : STYLE[K[0]] || 'steak', serve: E.serve || '', music: E.music || '', loud: E.loud || 1, poi: p, real: false, sections: [], items: [] };
    const say = s => { const t = s.replace(/\{N\}/g, whose(nm)).replace(/\{n\}/g, /pasta/i.test(nm) ? 'della casa' : nm.replace(/['’]s$/, '')); return GREEN.test(p.name || '') ? green(t) : t; }, plain = l => Object.assign({}, l, { own: false, name: PLAIN[l.food] || l.name.replace(/\{N\} (\w)/, (_, c) => c.toUpperCase()).replace(/ ?\{n\}/, '') });
    // what people go there for comes first, and is not on the card a second time
    const told = (E.known || []).map(taken).filter(l => l && have(l.food)).slice(0, 6), here = l => !told.some(q => q.food === l.food && q.tint === l.tint) && !(E.not || []).includes(l.food); if (told.length) told[0].own = true;
    const more = [], first = lines(K[0]).flatMap(s => s.L.map(l => l.food)); if (K.length > 1) for (const l of lines(K[1]).flatMap(s => s.L).sort((a, b) => b.own - a.own)) if (more.length < 2 && (FOOD[l.food].course === 'main' || CUPS.has(K[1])) && !(K[1] === 'breakfast' && !/eggs|pancakes/.test(l.food)) && have(l.food) && here(l) && !first.includes(l.food) && !more.some(q => q.food === l.food)) more.push(l);      // (a place with two kitchens has the best two of the second, if the first has nothing of the kind)
    const put = (name, L) => out.sections.push({ name, items: L.map(l => { const F = FOOD[l.food]; return { n: 0, food: l.food, tint: l.tint ? TINTS[l.tint] || null : null, name: say(l.name), text: say(l.text), price: l.fixed ? l.price : nice(l.price * dear), course: F.course, hot: F.hot, how: F.how, bites: F.bites, make: F.make, own: l.own }; }) });
    // the dishes of the house itself: in its sections, or by when they come. What there is to drink is ours if theirs is not known
    const COURSES = { first: 'To start', main: 'Mains', sweet: 'Sweet', drink: 'To drink' }, card = []; { let sec = null; const own = new Map(); for (const s of E.menu || []) { const h = /^=\s*(.+)/.exec(s); if (h) { card.push(sec = { name: h[1].trim(), L: [] }); continue; } const l = taken(s); if (!l || !have(l.food)) continue; l.own = /^!/.test(s); if (sec) sec.L.push(l); else { const c = FOOD[l.food].course; (own.get(c) || own.set(c, []).get(c)).push(l); } } for (const c in COURSES) if (own.has(c)) card.push({ name: COURSES[c], L: own.get(c) }); }
    const theirs = card.filter(s => s.L.length); if (theirs.reduce((n, s) => n + s.L.length, 0) > 3) {
      out.real = !E.guess; for (const s of theirs) put(s.name, s.L); if (!theirs.some(s => s.L.some(l => FOOD[l.food].course === 'drink'))) { const L = lines(K[0]).flatMap(s => s.L).filter(l => FOOD[l.food].course === 'drink' && have(l.food)); while (L.length > 4) L.splice(Math.floor(rnd() * L.length), 1); if (L.length) put('To drink', L.map(l => plain(l))); }
      let n = 0; for (const s of out.sections) for (const o of s.items) { o.n = ++n; o.section = s.name; out.items.push(o); } MADE.set(id, out); return out;
    }
    if (told.length) put('Favorites', told);
    const all0 = lines(K[0]), last = (CUPS.has(K[1]) ? null : all0.filter(s => s.L.some(l => FOOD[l.food].course === 'main' && have(l.food))).pop()) || all0[all0.length - 1];      // (after the last of the dishes of that kind, not between them)
    for (const s of all0) {
      let L = s.L.filter(l => have(l.food) && here(l)).map(l => told.length && l.own ? plain(l) : l); if (!L.length) continue; const main = L.some(l => FOOD[l.food].course === 'main'), all = L.every(l => FOOD[l.food].course === 'drink'); const most = (main ? 5 : 4) - (told.length > 2 ? 1 : 0); while (L.length > most) { const i = Math.floor(rnd() * L.length); if (!L[i].own) L.splice(i, 1); } if (all && L.length > 3 && !L[0].own && lines(K[0]).length > 5) L.splice(1 + Math.floor(rnd() * (L.length - 1)), 1);      // (what a card has room for: not the same choice in two places of a kind)
      put(s.name, L); if (s === last && more.length) put({ sushi: 'From the sushi bar', seafood: 'From the sea', mexican: 'And from Mexico', breakfast: 'Breakfast', coffee: 'Coffee', tea: 'Tea', boba: 'With pearls', sandwich: 'Sandwiches', french: 'And to eat' }[K[1]] || 'Also', more.splice(0).map(plain));
    }
    let n = 0; for (const s of out.sections) for (const o of s.items) { o.n = ++n; o.section = s.name; out.items.push(o); } if (!out.items.some(o => o.own)) out.items[0].own = true; MADE.set(id, out); return out;
  }
  // whether every line of every card can be brought (for a test page), and what is known of these places read -> what is wrong
  const check = (P = []) => { const bad = []; for (const k in HALL) { let own = 0; for (const s of HALL[k].menu) if (!/^=/.test(s)) { if (!taken(s)) bad.push(k + ': ' + s); if (/^!/.test(s)) own++; const q = s.replace(/^!/, '').split('|')[0].trim(); if (q.includes('/') && !TINTS[q]) bad.push(k + ': no colors ' + q); } if (own !== 1) bad.push(k + ': ' + own + ' dishes of the house'); } for (const c in CARDS) { let own = 0; for (const s of lines(c)) for (const l of s.L) { own += l.own ? 1 : 0; if (l.tint && !TINTS[l.tint]) bad.push(c + ': no colors ' + l.tint); if (!(l.price > 1) || !l.text || !l.name) bad.push(c + ': ' + l.name); } if (own !== 1) bad.push(c + ': ' + own + ' dishes of the house'); if (!STYLE[c]) bad.push(c + ': no print'); } for (const [, c] of BY.concat(NAMED)) for (const q of [].concat(c)) if (!CARDS[q]) bad.push('no card ' + q); for (const p of P) { const E = like(p); for (const s of (E.known || []).concat((E.menu || []).filter(s => !/^=/.test(s)))) if (!taken(s)) bad.push(p.name + ': ' + s); for (const k of E.kitchen || []) if (!CARDS[k]) bad.push(p.name + ': no kitchen ' + k); for (const k of E.not || []) if (!FOOD[k]) bad.push(p.name + ': no plate ' + k); if (E.print && E.print !== 'board' && !STYLES.has(E.print)) bad.push(p.name + ': no print ' + E.print); if (!menu(p).items.length) bad.push(p.name + ': an empty card'); } return bad; };
  return { of, menu, poiOf, short, whose, second, FOOD, TINTS, COLD, CARDS, HALL, STYLE, have, check };
})();
