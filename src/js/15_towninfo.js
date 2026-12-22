// =====================================================================================
// What is particular to each town and is not in its map data: its name, where the car is first put down, the two street names on
// the sign post of the home screen, and its gates. A gate leads to another town (to), and stands across a road where the map runs
// out: a point on the middle of the road, the compass heading of the way out through it, half the width of the road there, how far
// from the middle the lane coming into town is, the road it stands on and which end of it, and what it stands by, if anything.
// Going through a gate brings the car out of the gate in the other town that leads back.
// =====================================================================================
const TOWN_INFO = {
  kirkland: { name: 'Kirkland', signs: [['Market', 'ST'], ['Central', 'WAY']], start: { x: 1.2, z: -48, h: 354.9 }, gates: [
    { x: 371.0, z: 76.0, h: 72, w: 3.75, lane: 1.65, road: 'Central Way', end: 'east', to: 'redmond' }] },      // the east end of Central Way, the road that goes on to Redmond
  redmond: { name: 'Redmond', signs: [['Redmond', 'WAY'], ['Leary', 'WAY']], start: { x: 17.8, z: -10.1, h: 109.8 }, gates: [
    { x: -525.8, z: 6.9, h: 248, w: 8.7, lane: 3.3, road: 'Redmond Way', end: 'west', to: 'kirkland' },         // the west end of Redmond Way, the road in from Kirkland
    { x: 408.7, z: -273.0, h: 180, w: 3.75, lane: 1.65, road: '166th Ave NE', end: 'south', to: 'bellevue', by: 'Downtown Redmond Station' }] },   // under the station, where 166th Ave NE leaves the map: the way the trains go
  bellevue: { name: 'Bellevue', signs: [['Bellevue', 'WAY'], ['NE 8th', 'ST']], curbside: true, cars: 100, peds: 110,   // (a big downtown: more traffic and more people than the rule for the others gives)
    start: { x: -190.1, z: -69.0, h: 358 }, gates: [
    { x: 640.0, z: 75.0, h: 90, w: 9.9, lane: 4.5, road: 'NE 6th St', end: 'east', to: 'redmond', by: 'Bellevue Downtown Station' }] },   // beside the station, where NE 6th St goes on over the motorway
};
