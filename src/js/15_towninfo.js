// =====================================================================================
// What is particular to each town and is not in its map data: its name, where the car is first put down, the two street names on
// the sign post of the home screen, and how to get from there to the others, in the words of the home screen (away) and of the help
// (ways). The roads themselves are in 15_links.js, the train in 88_ride.js.
// =====================================================================================
const TOWN_INFO = {
  kirkland: { name: 'Kirkland', signs: [['Market', 'ST'], ['Central', 'WAY']], start: { x: 1.2, z: -48, h: 354.9 },
    away: 'drive over the hill to Redmond and take the train on to Bellevue', ways: 'Take Central Way east. It becomes NE 85th St and goes over the hill to Redmond, and the train to Bellevue leaves from there' },
  redmond: { name: 'Redmond', signs: [['Redmond', 'WAY'], ['Leary', 'WAY']], start: { x: 17.8, z: -10.1, h: 109.8 },
    away: 'ride the 2 Line to Bellevue or drive over the hill to Kirkland', ways: 'Redmond Way goes west over the hill to Kirkland. For Bellevue, stop at Downtown Redmond Station and press E to ride the 2 Line, or take 166th Ave NE south to SR 520' },
  bellevue: { name: 'Bellevue', signs: [['Bellevue', 'WAY'], ['NE 8th', 'ST']], curbside: true, cars: 100, peds: 110,   // (a big downtown: more traffic and more people than the rule for the others gives)
    start: { x: -190.1, z: -69.0, h: 358 },
    away: 'ride the 2 Line to Redmond, or take SR 520', ways: 'For Redmond, stop at Bellevue Downtown Station and press E to ride the 2 Line, or take NE 6th St east to SR 520' },
};
