// =====================================================================================
// The story's jobs: the ones that are driven. Each is taken on the street, from whoever
// is standing there with it (the Eastside, 86_city.js, which also keeps the order they
// come in, and what there is to do on the streets between them). A job is driven in
// your own car, the one you have bought and built up at Leo's garage (in police dress
// for the police's own jobs), and is made of stages: drive somewhere (against a
// clock, with something fragile on board, or with the police after you), stop for
// people (a crew that gets in, passengers who get out, someone who comes to the
// window), take a gate to the next town, reach a speed, slide for points, knock things
// down, follow a car without being noticed, or catch one. The car has to last: every
// crash takes something off it. How well it went earns one to three stars, and decides
// what it pays. Before a job the screen goes black and a card says what it is and what
// whoever is paying expects; afterwards another says how it went. Then it is back to
// the streets, where the job ended.
// =====================================================================================
const MISSION = (() => {
  const CHAPTERS = SAGA.CHAPTERS;    // (the story itself, its chapters and who is in it: 86_story.js)
  // Each mission: where it is in the path (ch; tale: what came of it, told on the story map the first time it is done), who it is from (from; boss: their name in BOSS below), what the card says (brief, goal; expect: what they expect, beyond
  // what the rules themselves say), the least engine it can be taken with (need: its clocks are set for a car of about 1500 kg with that engine; cop: the car is put in police dress), the town it starts in, the time of day, how busy the streets are
  // (traf), where the car is put down (at: [x, z, compass heading], or the name of a place to eat: at the curb outside it), its stages, and what the stars go by
  // (rate: 'time' the whole mission in seconds, 'spot' how near you came to being noticed, 'cargo' how much arrived in one piece) with what three and two of them
  // take (par). limit: seconds for the whole mission. tough: how much of each crash the car shrugs off (1 by default; 0: it cannot be wrecked).
  // A stage: t 'goto' (to: a place by name or [name, x, z]; secs; fragile: what is on board; heat: police; ppl: people there, ['in', n, kind] they get in,
  // ['out'] those on board get out, ['hand', n, kind] they come to the window), 'gate' (town: the gate to it is open, and the stage ends on the far side; heat goes
  // through with you), 'speed' (mph, secs), 'drift' (pts, secs), 'wreck' (n, secs), 'tail' (find: seconds to get to the car; secs: how long to follow it),
  // 'catch' (n cars, secs each).
  const LIST = [
    { id: 'order', ch: 0, name: 'First Order', kind: 'Delivery', from: 'Maya, dispatch', boss: 'Maya', town: 'kirkland', tod: 'sunset', at: [1.2, -48, 355],
      brief: 'You’re Teo’s brother, so I’m starting you small. The cook brings the order out to the car, and the customer’s standing on 3rd Ave waiting for it. Don’t make her wait long.', goal: 'Stop outside Zeitoon Grill for the order, then hand it to the customer on 3rd Ave before the clock runs out.',
      expect: ['The food is still hot when she gets it.'],
      stages: [{ t: 'goto', to: 'Zeitoon Grill', ppl: ['hand', 1, 'cook'], say: 'Stop outside Zeitoon Grill: the cook brings the order out', done: 'Order on board' }, { t: 'goto', to: ['3rd Ave drop-off', 184, 91], ppl: ['hand', 1, 'customer'], say: 'Hand it to the customer waiting on 3rd Ave', secs: 45, done: 'Delivered' }], rate: 'time', par: [45, 54] },
    { id: 'rush', ch: 0, name: 'Lunch Rush', kind: 'Delivery', from: 'Maya, dispatch', boss: 'Maya', town: 'kirkland', tod: 'day', at: 'Hanuman Thai Café',
      brief: 'Three orders, three people standing at the curb, and one clock for the lot. The car’s loaded, so plan your turns and keep it moving.', goal: 'Make three drops, on Lakeshore Plaza Dr, Kirkland Ave and Main St, on one clock.', limit: 180,
      expect: ['All three get their lunch. Nobody gets a cold one.'],
      stages: [{ t: 'goto', to: ['Lakeshore Plaza drop-off', 47, -70], ppl: ['hand', 1, 'customer'], say: 'First drop: Lakeshore Plaza Dr', done: 'One down' }, { t: 'goto', to: ['Kirkland Ave drop-off', 276, -103], ppl: ['hand', 1, 'customer'], say: 'Second drop: Kirkland Ave', done: 'Two down' }, { t: 'goto', to: ['Main St drop-off', 324, 112], ppl: ['hand', 1, 'customer'], say: 'Last drop: Main St', done: 'All delivered' }], rate: 'time', par: [130, 155] },
    { id: 'showoff', ch: 0, name: 'Show Off', kind: 'Stunt', from: 'Leo, mechanic', boss: 'Leo', town: 'kirkland', tod: 'sunset', need: 'v6', at: [325, 66, 252],
      brief: 'Anything with six cylinders or more, I’ll put a clock on. Your brother held the record on Central Way for two years. Wind it right out, then hang the tail out for me. And bring it back with the paint on.', goal: 'Hit 70 mph, then score 450 drift points. The handbrake (Space) in a turn starts a slide.',
      stages: [{ t: 'speed', mph: 70, secs: 35, say: 'Hit 70 mph', done: '70 mph' }, { t: 'drift', pts: 450, secs: 60, say: 'Score 450 drift points', done: 'Nice slide' }], rate: 'time', par: [43, 66] },
    { id: 'shadow', ch: 1, tale: 'It went home to the lot behind the police station. “So,” Vince said. “They are still looking for him too.”', name: 'Shadow', kind: 'Tail', from: 'Vince, crew boss', boss: 'Vince', town: 'kirkland', tod: 'night', need: 'v6', at: [1.2, -48, 355],
      brief: 'There is a car that has sat across from Maya’s kitchen three nights running. I want to know where it sleeps. Find it, stay on it and do not let them see you. Too close and they notice. Too far and they are gone.', goal: 'Find the marked car, then follow it for a full minute from 50 to 200 feet back. Do not touch it.',
      expect: ['He never knows you were there.'],
      stages: [{ t: 'tail', find: 55, secs: 60, near: 15, far: 61, say: 'Find the marked car and follow it unnoticed for 60 seconds', done: 'Got what we need' }], rate: 'spot', par: [0.25, 0.55] },
    { id: 'cake', ch: 1, name: 'Handle With Care', kind: 'Delivery', from: 'Maya, dispatch', boss: 'Maya', town: 'kirkland', tod: 'night', need: 'v6', at: 'Sirena Gelato',
      brief: 'Three tiers of ice cream cake for a party on Lake Ave, and they’re out on the sidewalk waiting for it. Every bump and every curb takes a piece off it, so drive like it’s glass. It’s also melting.', goal: 'Hand the cake to the party on Lake Ave W inside 90 seconds. Crashes and curbs damage it.',
      stages: [{ t: 'goto', to: ['Lake Ave W party', -62, 24], ppl: ['hand', 2, 'party'], say: 'Hand the cake to the party on Lake Ave W', secs: 90, fragile: 'Cake', done: 'Delivered' }], rate: 'cargo', par: [0.92, 0.7] },
    { id: 'sideways', ch: 1, name: 'Sideways', kind: 'Drift', from: 'Leo, mechanic', boss: 'Leo', town: 'kirkland', tod: 'night', need: 'v6', at: [1.2, -48, 355],
      brief: 'Empty streets and fresh tires. Show me you can hold a slide: handbrake in, steer through it, and do it again. Touch nothing.', goal: 'Score 800 drift points in 85 seconds. Longer, faster slides score more.',
      stages: [{ t: 'drift', pts: 800, secs: 85, say: 'Score 800 drift points', done: 'That will do' }], rate: 'time', par: [57, 75] },
    { id: 'clear', ch: 2, name: 'Clearance', kind: 'Demolition', from: 'Nora, city contractor', boss: 'Nora', town: 'kirkland', tod: 'day', tough: 0, need: 'v6', at: [52, -24, 79],
      brief: 'The city is replacing the street furniture on Central Way and the old stuff has to go today. Your car can take it: go fast enough and it folds, and the heavier the car, the less speed that takes. My crew starts paving in a minute, so be done by then.', goal: 'Knock down 12 signs, lamp posts, bins or small trees in 80 seconds.',
      stages: [{ t: 'wreck', n: 12, secs: 80, say: 'Knock down 12 signs, lamp posts, bins or small trees', done: 'Street cleared' }], rate: 'time', par: [48, 64] },
    { id: 'pickup', ch: 2, name: 'The Pickup', kind: 'Getaway', from: 'Vince, crew boss', boss: 'Vince', town: 'kirkland', tod: 'night', tough: 0.7, need: 'v6', at: [1.2, -48, 355],
      brief: 'Three of my people are standing on Park Ln. Stop right by them and wait until the last door shuts. The moment they are in, the police are on you, and they will ram you: if they pin the car, it is over. Get everyone to the safehouse on Lake Ave and let them out.', goal: 'Pick up the crew of three on Park Ln, then reach the safehouse on Lake Ave W with three police cars after you and let them out. Do not get pinned.',
      expect: ['All three of them walk into that safehouse.'],
      stages: [{ t: 'goto', to: ['Crew, Park Ln', 252, -46], ppl: ['in', 3, 'crew'], say: 'Pick up the crew of three on Park Ln', secs: 53, done: 'Crew on board' }, { t: 'goto', to: ['Safehouse', -62, 24], ppl: ['out'], say: 'Get them to the safehouse on Lake Ave W', heat: { n: 3, k: 1, more: 24, max: 4 }, done: 'Safe' }], rate: 'time', par: [92, 114] },
    { id: 'badge', ch: 2, tale: 'Diaz signed for the car herself. “Your brother never once asked what was in it for him,” she said. “That should have worried me more than it did.”', name: 'Badge', kind: 'Police', from: 'Sergeant Diaz', boss: 'Diaz', town: 'kirkland', tod: 'night', cop: true, tough: 0.5, need: 'v6', at: [1.2, -48, 355],
      brief: 'Three stolen cars are loose downtown tonight. Our lights are on your car, so tonight it is a unit, and one nobody out there has seen before. Each of the three flashes its lights when it knows it has been seen. Stop them, and do it before they are out of town.', goal: 'Ram three flashing cars, one after another, before each one’s time runs out.',
      expect: ['Your car comes back under its own power.'],
      stages: [{ t: 'catch', n: 3, secs: [44, 38, 33], say: 'Ram three flashing cars, one after another', done: 'All three stopped' }], rate: 'time', par: [60, 88] },
    { id: 'loop', ch: 3, tale: 'Dana got out and walked right round your car, twice. “Okay,” she said. “You’re not him. But you’re not nobody.”', name: 'Lake Loop', kind: 'Sprint', from: 'Dana, driver', boss: 'Dana', town: 'kirkland', tod: 'sunset', tough: 0.6, need: 'v6', at: [325, 66, 252],
      brief: 'So you’re the brother. Everybody says you drive like him. Everybody’s being nice. Lake loop: down Central, along the water, back up Kirkland Ave, finish on Main. I do it in two fifteen in a car with more miles on it than you’ve got days. Keep up, and I’ll tell Leo you’re worth a V8.', goal: 'Drive through four checkpoints around downtown Kirkland before the clock runs out.', limit: 200,
      stages: [{ t: 'goto', to: ['Checkpoint 1', 184, 91], say: 'Checkpoint 1: west to 3rd Ave', done: 'Checkpoint 1' }, { t: 'goto', to: ['Checkpoint 2', 47, -70], say: 'Checkpoint 2: down to Lakeshore Plaza Dr', done: 'Checkpoint 2' }, { t: 'goto', to: ['Checkpoint 3', 276, -103], say: 'Checkpoint 3: east on Kirkland Ave', done: 'Checkpoint 3' }, { t: 'goto', to: ['Finish', 324, 112], say: 'The finish: Main St', done: 'Finished' }], rate: 'time', par: [135, 160] },
    { id: 'crosstown', ch: 4, tale: 'A man in a white jacket was leaning on the last cone. “Marco,” he said, and nothing else, and looked at your car for a long time.', name: 'Crosstown', kind: 'Sprint', from: 'Leo, mechanic', boss: 'Leo', town: 'redmond', tod: 'sunset', tough: 0.6, need: 'v8', at: [17.8, -10.1, 109.8],
      brief: 'New town, bigger roads, and nothing under eight cylinders gets a start from me here. Four checkpoints across Redmond. Dana ran it in 2:25 and Marco in 2:00. I told them you’d beat both.', goal: 'Drive through four checkpoints across Redmond before the clock runs out.', limit: 205,
      stages: [{ t: 'goto', to: ['Checkpoint 1', 424, -78], say: 'Checkpoint 1: east on Redmond Way', done: 'Checkpoint 1' }, { t: 'goto', to: ['Checkpoint 2', 385, 111], say: 'Checkpoint 2: north on 166th Ave NE', done: 'Checkpoint 2' }, { t: 'goto', to: ['Checkpoint 3', -31, 128], say: 'Checkpoint 3: west on NE 80th St', done: 'Checkpoint 3' }, { t: 'goto', to: ['Finish', -398, 1], say: 'The finish: Bear Creek Parkway', done: 'Finished' }], rate: 'time', par: [120, 145] },
    { id: 'cross', ch: 4, tale: 'The driver was a kid called Benny who had been taking twenties out of the chop shop till. Vince let him walk. “It was not him I was worried about,” he said, and did not say who.', name: 'Double Cross', kind: 'Tail', from: 'Vince, crew boss', boss: 'Vince', town: 'redmond', tod: 'night', need: 'v8', at: [17.8, -10.1, 109.8],
      brief: 'One of mine is meeting someone he should not. Follow him and stay out of sight. If he runs, he is not one of mine any more: stop the car.', goal: 'Follow the marked car unnoticed for 50 seconds. Then it runs: ram it before it gets away.',
      stages: [{ t: 'tail', find: 55, secs: 50, near: 15, far: 61, say: 'Find the marked car and follow it unnoticed for 50 seconds', done: 'He has seen you' }, { t: 'catch', n: 1, secs: [38], same: true, say: 'It runs: ram it before it gets away', done: 'Stopped' }], rate: 'time', par: [85, 110] },
    { id: 'bigone', ch: 4, name: 'The Big One', kind: 'Getaway', from: 'Vince, crew boss', boss: 'Vince', town: 'redmond', tod: 'night', tough: 0.7, need: 'v8', at: [-398, 1, 109],
      brief: 'This is the one we have been working up to: a Lakeline cash room on Leary Way. Four of mine come out of it with every patrol car in Redmond behind them. Wait for the last door, then get them across town to the safehouse on NE 80th, and whatever happens after that, do not stop until you are there.', goal: 'Pick up the crew of four on Leary Way, then cross town to the safehouse on NE 80th St and let them out. Three police cars to start, and more keep joining. Do not get pinned.',
      expect: ['Four went in. Four come out at the safehouse.'],
      stages: [{ t: 'goto', to: ['Crew, Leary Way', 95, -23], ppl: ['in', 4, 'crew'], say: 'Pick up the crew of four on Leary Way', secs: 75, done: 'Crew on board' }, { t: 'goto', to: ['Safehouse', 422, 122], ppl: ['out'], say: 'Get them to the safehouse on NE 80th St', heat: { n: 3, k: 1, more: 17, max: 5 }, done: 'Safe' }], rate: 'time', par: [92, 118] },
    { id: 'slip', ch: 5, tale: 'Marco paid without counting it and handed over a gate pass for Bellevue. “Voss’s people. That’s who I talked to. He pays better than Vince, kid. He pays better than anybody.”', name: 'Pink Slip', kind: 'Sprint', from: 'Marco, driver', boss: 'Marco', town: 'redmond', tod: 'night', tough: 0.6, need: 'v8', at: [-398, 1, 109],
      brief: 'Bear Creek to the middle of town, the long way round: up to NE 80th, out east to 166th, down to Redmond Way and back in. Two minutes fifty is the time to beat. I’ll be at the finish with the money, or I’ll be gone with yours.', goal: 'Drive through four checkpoints across Redmond before the clock runs out.', limit: 170,
      stages: [{ t: 'goto', to: ['Checkpoint 1', -31, 128], say: 'Checkpoint 1: NE 80th St', done: 'Checkpoint 1' }, { t: 'goto', to: ['Checkpoint 2', 385, 111], say: 'Checkpoint 2: east to 166th Ave NE', done: 'Checkpoint 2' }, { t: 'goto', to: ['Checkpoint 3', 424, -78], say: 'Checkpoint 3: south to Redmond Way', done: 'Checkpoint 3' }, { t: 'goto', to: ['Finish', 17.8, -10.1], say: 'The finish: back west on Redmond Way', done: 'Finished' }], rate: 'time', par: [145, 158] },
    { id: 'site', ch: 5, name: 'Site Visit', kind: 'Demolition', from: 'Dana, driver', boss: 'Dana', town: 'redmond', tod: 'night', tough: 0, need: 'v8', at: [17.8, -10.1, 109.8],
      brief: 'Lakeline’s putting up a tower off Leary Way, and they’ve dressed the whole street for it. New signs, new lamps, little trees in boxes. I spent a night in a cell for those people. Let’s take their street back off them. Bring something heavy.', goal: 'Knock down 14 signs, lamp posts, bins or small trees in 90 seconds.',
      stages: [{ t: 'wreck', n: 14, secs: 90, say: 'Knock down 14 signs, lamp posts, bins or small trees', done: 'Their street is yours' }], rate: 'time', par: [60, 76] },
    { id: 'fare', ch: 6, name: 'Uptown Fare', kind: 'Chauffeur', from: 'Ines, hotel concierge', boss: 'Ines', town: 'bellevue', tod: 'day', need: 'v8', at: [-190.1, -69, 358],
      brief: 'A guest of ours is done shopping at Bellevue Square and has a meeting at City Hall. She tips for a smooth ride and she notices every bump. Downtown is busy at this hour. I said you were our best.', goal: 'Pick up the guest outside Bellevue Square, then drive her across downtown to City Hall without shaking her up.',
      expect: ['She steps out at City Hall as calm as she got in.'],
      stages: [{ t: 'goto', to: ['Guest, Bellevue Square', -197, 140], ppl: ['in', 1, 'guest'], say: 'Pick up the guest outside Bellevue Square', secs: 45, done: 'Guest on board' }, { t: 'goto', to: ['City Hall', 403, -25], ppl: ['out'], say: 'Drive her to City Hall on 110th Ave NE', secs: 120, fragile: 'Comfort', done: 'She is at her meeting' }], rate: 'cargo', par: [0.9, 0.7] },
    { id: 'canyon', ch: 6, name: 'Glass Canyon', kind: 'Sprint', from: 'Leo, mechanic', boss: 'Leo', town: 'bellevue', tod: 'sunset', tough: 0.6, need: 'v8', at: [-190.1, -69, 358],
      brief: 'Bellevue: wide avenues, long lights, and towers that throw the sound of an engine right back at you. Five checkpoints, up to NE 8th, down 108th, out to 112th and back along Main. Nobody’s done it in under 3:05. Teo never got the chance to try.', goal: 'Drive through five checkpoints around downtown Bellevue before the clock runs out.', limit: 260,
      stages: [{ t: 'goto', to: ['Checkpoint 1', 100, 290], say: 'Checkpoint 1: east on NE 8th St', done: 'Checkpoint 1' }, { t: 'goto', to: ['Checkpoint 2', 205, 60], say: 'Checkpoint 2: south on 108th Ave NE', done: 'Checkpoint 2' }, { t: 'goto', to: ['Checkpoint 3', 500, -108], say: 'Checkpoint 3: east on NE 4th St', done: 'Checkpoint 3' }, { t: 'goto', to: ['Checkpoint 4', 300, -512], say: 'Checkpoint 4: west on Main St', done: 'Checkpoint 4' }, { t: 'goto', to: ['Finish', -360, -508], say: 'The finish: Old Main St', done: 'Finished' }], rate: 'time', par: [185, 222] },
    { id: 'inside', ch: 6, name: 'Inside Man', kind: 'Tail', from: 'Vince, crew boss', boss: 'Vince', town: 'bellevue', tod: 'night', tough: 0.7, need: 'v8', at: [-190.1, -69, 358],
      brief: 'I have a man inside Lakeline, in one of those towers, and somebody is on to him. First find out who: follow their car. Then get my man from the transit center and take him to Old Main. Expect company once he is in the car.', goal: 'Follow the marked car unnoticed for 45 seconds, pick up the inside man at the transit center, then get him to Old Main St with the police after you.',
      expect: ['My man is not seen getting into your car by anyone who matters.'],
      stages: [{ t: 'tail', find: 60, secs: 45, near: 15, far: 61, say: 'Find the marked car and follow it unnoticed for 45 seconds', done: 'Got the plate' }, { t: 'goto', to: ['Inside man, transit center', 285, 71], ppl: ['in', 1, 'contact'], say: 'Pick up the inside man at the transit center on NE 6th St', pace: 8.5, done: 'He is in' }, { t: 'goto', to: ['Drop, Old Main St', -360, -508], ppl: ['out'], say: 'Get him to Old Main St', heat: { n: 2, k: 1, more: 20, max: 4 }, done: 'Gone to ground' }], rate: 'time', par: [165, 205] },
    { id: 'station', ch: 6, name: 'Station Job', kind: 'Getaway', from: 'Vince, crew boss', boss: 'Vince', town: 'bellevue', tod: 'night', tough: 0.7, need: 'v8', at: [403, 250, 180],
      brief: 'Three of mine come off the train at Bellevue Downtown with a bag each. Bellevue will be closed to us within the minute, so do not stay in it: out through the gate on NE 6th, and they will follow you through. The safehouse is on the far side of Redmond.', goal: 'Pick up the crew of three at Bellevue Downtown Station, take the NE 6th St gate to Redmond with the police after you, then cross Redmond to the safehouse on Bear Creek Parkway.',
      expect: ['Nothing of this job is left in Bellevue by morning.'],
      stages: [{ t: 'goto', to: ['Crew, Bellevue Downtown Station', 403, 95], ppl: ['in', 3, 'crew'], say: 'Pick up the crew of three at Bellevue Downtown Station', secs: 30, done: 'Crew on board' }, { t: 'gate', town: 'redmond', say: 'Take the NE 6th St gate to Redmond', heat: { n: 3, k: 1, more: 22, max: 4, carry: 2 }, done: 'Redmond' }, { t: 'goto', to: ['Safehouse, Bear Creek Pkwy', -398, 1], ppl: ['out'], say: 'Cross Redmond to the safehouse on Bear Creek Parkway', heat: { n: 0, k: 1, more: 20, max: 4 }, done: 'Safe' }], rate: 'time', par: [112, 138] },
    { id: 'home', ch: 7, tale: 'Teo slept fourteen hours on the loft floor with his shoes on. When he woke up he looked at you for a while and said, “You got tall.”', name: 'Homecoming', kind: 'Getaway', from: 'Maya, dispatch', boss: 'Maya', town: 'bellevue', tod: 'night', tough: 0.7, need: 'v8', at: [-190.1, -69, 358],
      brief: 'I’m done lying to you. I knew he was alive. I didn’t know where, and I told myself that was the same as not knowing. There’s a car watching the valet stand. Find out whose it is, then get Teo out through the gate before they work out what you’re driving. The loft in Redmond. I’ll have the door open.', goal: 'Follow the marked car unnoticed for 40 seconds, pick up Teo outside the hotel on NE 8th St, take the gate to Redmond with the police after you, and reach the loft on NE 80th St.',
      expect: ['He gets into the car before anybody who is watching sees which one.'],
      stages: [{ t: 'tail', find: 60, secs: 40, near: 15, far: 61, say: 'Find the marked car and follow it unnoticed for 40 seconds', done: 'It is one of Voss’s' }, { t: 'goto', to: ['Teo, NE 8th St', 100, 290], ppl: ['in', 1, 'teo'], say: 'Pick up Teo outside the hotel on NE 8th St', pace: 8.5, done: 'He is in' }, { t: 'gate', town: 'redmond', say: 'Take the NE 6th St gate to Redmond', heat: { n: 2, k: 1, more: 20, max: 4, carry: 2 }, done: 'Redmond' }, { t: 'goto', to: ['The loft, NE 80th St', 422, 122], ppl: ['out'], say: 'Get him to the loft on NE 80th St', heat: { n: 0, k: 1, more: 20, max: 4 }, done: 'Home' }], rate: 'time', par: [185, 230] },
    { id: 'haul', ch: 8, name: 'Long Haul', kind: 'Delivery', from: 'Maya, dispatch', boss: 'Maya', town: 'kirkland', tod: 'day', frag: 0.5, need: 'v8', at: 'Sirena Gelato',
      brief: 'Voss’s daughter gets married in Old Bellevue on Saturday, and guess whose kitchen got the cake. Ours from here and a second tier from the bakery in Redmond: two gates and three towns with glass on the back seat. I wouldn’t ask anyone else.', goal: 'Take the cake through the gate to Redmond, collect the second tier on Leary Way, go on through the gate to Bellevue and hand both over on Old Main St, on one clock.', limit: 330,
      expect: ['Both tiers arrive looking like cake.'],
      stages: [{ t: 'gate', town: 'redmond', say: 'Take the Central Way gate to Redmond', fragile: 'Cake', done: 'Redmond' }, { t: 'goto', to: ['Bakery, Leary Way', 95, -23], ppl: ['hand', 1, 'cook'], say: 'Collect the second tier on Leary Way', fragile: 'Cake', done: 'Second tier on board' }, { t: 'gate', town: 'bellevue', say: 'Take the 166th Ave NE gate to Bellevue', fragile: 'Cake', done: 'Bellevue' }, { t: 'goto', to: ['Wedding, Old Main St', -360, -508], ppl: ['hand', 2, 'party'], say: 'Hand the cake over on Old Main St', fragile: 'Cake', done: 'Delivered' }], rate: 'cargo', par: [0.85, 0.6] },
    { id: 'sweep', ch: 8, name: 'Clean Sweep', kind: 'Police', from: 'Sergeant Diaz', boss: 'Diaz', town: 'redmond', tod: 'night', cop: true, tough: 0.5, need: 'v8', at: [17.8, -10.1, 109.8],
      brief: 'They are not stolen cars tonight. They are Voss’s cash cars, two in Redmond and two in Bellevue, moving his month before the wedding, and they talk to each other: once the first one is stopped, the rest know. Stop all four, and what is left has to sit in one room until Saturday.', goal: 'Ram two flashing cars in Redmond, take the gate to Bellevue, and ram two more there.',
      expect: ['Four cars stopped, two towns, one shift.'],
      stages: [{ t: 'catch', n: 2, secs: [44, 37], say: 'Ram two flashing cars in Redmond', done: 'Redmond is clear' }, { t: 'gate', town: 'bellevue', pace: 8.2, plus: 15, say: 'Take the 166th Ave NE gate to Bellevue', done: 'Bellevue' }, { t: 'catch', n: 2, secs: [44, 35], say: 'Ram two flashing cars in Bellevue', done: 'All four stopped' }], rate: 'time', par: [154, 198] },
    { id: 'lastjob', ch: 8, tale: 'Four bags on the bed, and this time it is not paper. Teo counted it twice and then sat down on the floor.', name: 'The Last Job', kind: 'Getaway', from: 'Vince, crew boss', boss: 'Vince', town: 'bellevue', tod: 'night', tough: 0.6, need: 'v8', at: [-190.1, -69, 358],
      brief: 'Last one, and then none of us ever does this again. Four of mine walk out from under Bellevue Square at closing time with what was in Voss’s counting room. You take them out of Bellevue, across Redmond and home to Kirkland, and every police car in three towns will know your plate by the first gate. Lake Ave. The old safehouse. Do not stop for anything.', goal: 'Pick up the crew of four outside Bellevue Square, take the gate to Redmond, cross Redmond to the gate for Kirkland, and reach the safehouse on Lake Ave W. The police follow you through every gate.',
      expect: ['Everybody goes home.'],
      stages: [{ t: 'goto', to: ['Crew, Bellevue Square', -197, 140], ppl: ['in', 4, 'crew'], say: 'Pick up the crew of four outside Bellevue Square', secs: 39, done: 'Crew on board' }, { t: 'gate', town: 'redmond', say: 'Take the NE 6th St gate to Redmond', heat: { n: 2, k: 1, more: 22, max: 4, carry: 2 }, done: 'Redmond' }, { t: 'gate', town: 'kirkland', say: 'Cross Redmond to the Redmond Way gate for Kirkland', heat: { n: 0, k: 1, more: 20, max: 4, carry: 2 }, done: 'Kirkland' }, { t: 'goto', to: ['Safehouse', -62, 24], ppl: ['out'], say: 'Get them to the safehouse on Lake Ave W', heat: { n: 0, k: 1.03, more: 18, max: 4 }, done: 'Home' }], rate: 'time', par: [253, 308] },
  ];
  // Who the work comes from, and what each of them has to say afterwards: win[stars - 1], and fail by what went wrong (any: everything else).
  const BOSS = {
    Maya: { win: ['It got there. Next time get it there sooner.', 'On time and in one piece. That’s the job.', 'Fast, clean, and the customer called to say so. You’re my first call from now on.'],
      fail: { time: 'Cold food is a refund, and refunds come out of your pay.', broken: 'I’m not sending out a box of crumbs. Go again.', wrecked: 'That car is how you make money, and how I do. Bring it back still rolling.', busted: 'They boxed you in. Go round them next time, not through them.', any: 'That’s not how this goes. Again.' } },
    Leo: { win: ['You got there. The car deserved better.', 'Not bad. I could hear you holding back.', 'That’s what that engine’s for. Don’t tell the others your time.'],
      fail: { time: 'Too slow. My grandmother drives it harder than that.', wrecked: 'I put that car together for your brother. Bring it back the shape I left it in.', any: 'Bring it back and we’ll try that again.' } },
    Dana: { win: ['You finished. So does the bus.', 'Not bad. Teo would’ve braked later.', 'Okay. That’s his line through the last corner. Where’d you learn that?'],
      fail: { time: 'Too slow. I had time to park and get a coffee.', wrecked: 'You bent it. Leo’s going to love you.', any: 'Again. I’ve got all night.' } },
    Marco: { win: ['You win. Barely. I’ve had worse days.', 'That’s my time, gone. Take the money.', 'Nobody’s done that to me since your brother.'],
      fail: { time: 'Too slow, little brother. Go again. The pass is still on the table.', wrecked: 'You can’t win it from a tow truck.', any: 'Again? I’ve got nowhere to be until I have.' } },
    Vince: { win: ['It is done. I have seen it done better.', 'Good. You are worth what I pay you.', 'Nobody saw a thing, nobody is hurt, everybody is home. That is the whole job.'],
      fail: { busted: 'I pay you to drive, not to get boxed in.', spotted: 'He saw you. Now he knows somebody is looking.', hit: 'I said follow him. I did not say park in his trunk.', lost: 'You lost him. Find him again, and stay on him this time.', nofind: 'He was right there and you were not.', time: 'My people were standing in the street waiting for you.', away: 'He is gone, and what he knows went with him.', wrecked: 'A getaway car that does not get away. Wonderful.', any: 'Do it again, and do it right.' } },
    Nora: { win: ['It is cleared. The paving crew had to wait for you.', 'Cleared on schedule. Send me the invoice.', 'Ahead of schedule. I did not know that was possible in this town.'],
      fail: { time: 'My crew is standing around on the clock. So are you, as of now.', any: 'That was not the job. Again.' } },
    Diaz: { win: ['They are stopped. Write it up, and write it up neatly.', 'Good work, officer. Clean stops.', 'Textbook. I am putting your name in for the fast unit for good.'],
      fail: { away: 'That one is out of town and somebody else’s problem now. It should have been ours.', time: 'They do not wait for us, officer.', wrecked: 'You have written off a car with our lights on it. I will be the one explaining that.', any: 'Again, officer.' } },
    Ines: { win: ['She arrived. She also mentioned the ride.', 'She was content. Thank you.', 'She asked for you by name for the ride back. That does not happen.'],
      fail: { time: 'Her meeting started without her. We do not do late.', broken: 'She got out and walked. In those shoes. I have never been so embarrassed.', wrecked: 'We will be hearing from her lawyer. And from our insurer.', any: 'Our guests expect better. So do I.' } },
  };
  // What the people a mission puts on the street look like: [shirt, trousers, skin, hair, shoes, long sleeves]
  const FOLK = {
    crew: [[0x8a8f96, 0x2f3338, 0xd9a47e, 0x1b1512, 0xe8e6e0, 1], [0x8a2f2f, 0x23262b, 0x8d5a3b, 0x26262a, 0x1a1a1c, 1], [0xb08a5c, 0x2f3b55, 0xf0c9a8, 0x4a3323, 0x2a2f3a, 1], [0x4f6f8a, 0x2f3338, 0xb97f57, 0x1b1512, 0xe8e6e0, 1]],
    cook: [[0xf2f2f0, 0x23262b, 0xd9a47e, 0x1b1512, 0x1a1a1c, 0]],
    customer: [[0xd8703a, 0x2f3b55, 0xf0c9a8, 0x6b4a2c, 0xe8e6e0, 0], [0x2e6f7a, 0x6b6f76, 0x8d5a3b, 0x1b1512, 0x3a2a20, 1], [0xc9a227, 0x23262b, 0xd9a47e, 0x2e2018, 0x1a1a1c, 0]],
    party: [[0x7a3b69, 0x23262b, 0xf4d6bd, 0x9a7b4f, 0x1a1a1c, 0], [0xe6e2d8, 0x2f3b55, 0xb97f57, 0x1b1512, 0x3a2a20, 1]],
    guest: [[0x2b3350, 0x2b3350, 0xf0c9a8, 0xc8b28a, 0x1a1a1c, 1]],
    contact: [[0x6f7378, 0x4a4038, 0xd9a47e, 0x2e2018, 0x5a5a5e, 1]],
    teo: [SAGA.CAST.Teo.look],
  };
  const WHO = { crew: ['the crew', 'Crew'], cook: ['the cook', 'Order'], customer: ['the customer', 'Customer'], party: ['the party', 'Party'], guest: ['the guest', 'Guest'], contact: ['your man', 'Contact'], teo: ['Teo', 'Teo'] };
  const el = { n: $('msN'), t: $('msT'), l: $('msL'), bar: $('msBar'), tm: $('msTm'), msg: $('msMsg'), heat: $('msHeat'), cut: $('msCut'), res: $('mxRes'), rK: $('mxRK'), rT: $('mxRT'), rS: $('mxRS'), rQ: $('mxRQ'),
    k: $('mxK'), jt: $('mxT'), q: $('mxQ'), doL: $('mxDo'), exH: $('mxEH'), exL: $('mxEx'), need: $('mxNeed'), go: $('mxGo'), goT: $('mxGoT'), back: $('mxBack') };
  const rnd = window.TEST ? mulberry(TEST.misseed || 53) : Math.random, shown = {};
  let state = 'off', cur = null, ci = -1, si = 0, st = null, S = null, t = 0, clock = 0, msgT = 0, brakeT = 0, copT = 0, todBefore = null, trafBefore = null, starting = false, cargo = 1, cond = 1, peak = 0, lastCar = null, why = '', result = null;
  let cut = null, outT = 0, countK = 0, aboard = [], pend = [], came = 0, tidyT = 0;   // cut: the card that is on the black screen; aboard: who is in the car (what each looks like); pend: police on their way through a gate
  // ---- what has been done so far (kept with the other records, 87_home.js): for each mission finished, its stars and its best result
  const prog = () => STORE.d.missions, got = i => prog()[LIST[i].id] || null;
  const clockText = v => { v = Math.max(0, v); return Math.floor(v / 60) + ':' + String(Math.floor(v % 60)).padStart(2, '0'); };
  const far = c => Math.hypot(c.x - P.x, c.z - P.z), feet = m => Math.max(10, Math.round(m * 3.281 / 10) * 10) + ' ft', mphNow = () => Math.hypot(P.v, P.kl) * 2.237, pct = v => Math.round(v * 100) + '%';
  const labels = () => { $('bTod').firstChild.textContent = $('hTime').textContent = 'Time: ' + todName; };
  const townsOf = m => { const a = [m.town]; for (const s of m.stages) if (s.t === 'gate' && a[a.length - 1] !== s.town) a.push(s.town); return a.map(id => TOWN_INFO[id].name); };   // every town the job goes through, in order
  const carText = m => 'your ' + carWord(RIDE.car) + ', ' + ENGINES[tuneOf(RIDE).engine].name + (m.cop ? ', in police dress' : '');
  const rideOf = m => m.cop ? Object.assign(copRide(), { engine: RIDE.engine, ups: RIDE.ups }) : null;   // a job is driven in the player's own car: as it is, or in police dress (with its engine and its parts) for the police's own jobs
  const JOB_CAP = [0, 0, 32, 32, 41, 41, 41, 41, 52, 52];   // (the most the police can do in a job, m/s, by its chapter: 86_city.js, COP_TOP)   // the most the police after the car can do in a job of each chapter, m/s (as in the streets of Grand Thief Auto VII, 86_city.js: about three, four and five stars' worth), so that a car with more engine than the job asks for can leave them behind
  function say(text, secs, warn) { el.msg.textContent = text; el.msg.classList.toggle('warn', !!warn); el.msg.classList.add('show'); msgT = secs; }
  function placeOf(to) {          // a stop: a place to eat by its name on the map, or [name, x, z]
    if (typeof to === 'string') { const p = NAV.places.find(q => q.name === to); return p ? Object.assign({}, p, { quiet: true }) : null; }
    return { name: to[0], x: to[1], z: to[2], h: 0, quiet: true, tgt: null };
  }
  function spot(at) { if (Array.isArray(at)) return at; const p = placeOf(at), c = p && NAV.curb(p); return c ? [c.x, c.z, c.hd] : [START.x, START.z, START.h]; }   // where the car is put down
  function put(x, z, h) { Object.assign(P, { x, z, h: h * D2R, v: 0, steer: 0, kl: 0, kw: 0, pin: 0, pinT: 0, pinS: 0, pinB: false, pinK: 0, holdT: 0, dr: 0, skid: 0 }); camInit = false; }

  // ---- things in the world: a column of light over the next stop, and a marker over the car that is being followed
  const beamTex = (() => { const c = mkCanvas(4, 64), g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 64); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(1, 'rgba(255,255,255,0.8)'); g.fillStyle = gr; g.fillRect(0, 0, 4, 64); return new THREE.CanvasTexture(c); })();
  const beacon = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 2.4, 28, 28, 1, true), new THREE.MeshBasicMaterial({ map: beamTex, color: 0xff3d95, transparent: true, opacity: 0.6, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, toneMapped: false, fog: false }));
  beacon.visible = false; beacon.renderOrder = 4;
  function beaconAt() { const q = NAV.at(-0.01), pl = S.pl, g = S.gate; if (beacon.parent !== world) world.add(beacon); beacon.position.set(g ? g.x : q ? q[0] : pl.x, 14, g ? g.z : q ? q[1] : pl.z); beacon.visible = !g; }   // (a gate is its own light)
  const markTex = (() => { const c = mkCanvas(64, 64), g = c.getContext('2d'); g.fillStyle = '#ffd23d'; g.strokeStyle = '#15181d'; g.lineWidth = 6; g.lineJoin = 'round'; g.beginPath(); g.moveTo(32, 58); g.lineTo(7, 12); g.lineTo(57, 12); g.closePath(); g.fill(); g.stroke(); return new THREE.CanvasTexture(c); })();
  const mark = new THREE.Sprite(new THREE.SpriteMaterial({ map: markTex, transparent: true, depthWrite: false, toneMapped: false, fog: false })); mark.scale.set(1.5, 1.5, 1); mark.renderOrder = 6;
  function marked(c) { if (mark.parent) mark.parent.remove(mark); if (c) { c.g.add(mark); mark.position.set(0, 3.3, 0); } }
  const tagTex = (() => { const c = mkCanvas(64, 64), g = c.getContext('2d'); g.fillStyle = '#ff3d95'; g.strokeStyle = '#ffffff'; g.lineWidth = 6; g.lineJoin = 'round'; g.beginPath(); g.moveTo(32, 58); g.lineTo(7, 12); g.lineTo(57, 12); g.closePath(); g.fill(); g.stroke(); return new THREE.CanvasTexture(c); })();
  const tag = new THREE.Sprite(new THREE.SpriteMaterial({ map: tagTex, transparent: true, depthWrite: false, toneMapped: false, fog: false })); tag.scale.set(1.25, 1.25, 1); tag.renderOrder = 6; tag.visible = false;   // over the people who are waiting for the car
  function tagAt(x, z) { if (x === undefined) { tag.visible = false; return; } if (tag.parent !== world) world.add(tag); tag.position.set(x, 2.75, z); tag.visible = true; }

  // ---- cars: one to follow or to catch, and the police
  function pickCar(lo, hi) {      // one of the cars out there, this far away by choice, that can be kept in town
    const all = TRAF.cars.filter(c => c.halt <= 0 && !c.cop && !c.kn && !c.free && !c.ch && TRAF.keeps(c)), mid = (lo + hi) / 2; let pool = all.filter(c => far(c) > lo && far(c) < hi);
    if (!pool.length) pool = all.sort((a, b) => Math.abs(far(a) - mid) - Math.abs(far(b) - mid)).slice(0, 3);
    return pool.length ? pool[Math.floor(rnd() * pool.length)] : null;
  }
  function police(first) {        // one more police car comes after you: by choice a car that is out of sight, which turns into one where you cannot see it happen (as in a Pursuit, 86_chase.js)
    const rest = TRAF.cars.filter(c => !c.ch && c.halt <= 0 && !c.keep); if (!rest.length) return false; const lo = first ? 130 : 55, near1 = (a, b) => far(a) - far(b);   // (the first of them from a good way off: the car is already moving, and one that turned on it from just up the street would have it at once)
    let pool = rest.filter(c => far(c) > lo && (c.cop || TRAF.unseen(c))).sort(near1), c = pool.length ? pool[Math.floor(rnd() * Math.min(3, pool.length))] : TRAF.cars.length < TRAF.busy().keep + 6 ? TRAF.addUnseen(8) : null;
    if (!c) { pool = rest.filter(q => far(q) > lo * 0.6).sort(near1); c = pool.length ? pool[0] : rest.sort((a, b) => far(b) - far(a))[0]; }
    TRAF.pursue(c); return true;
  }
  const eased = h => { const k = CITY.crew(cur.id); return !k ? h : Object.assign({}, h, { n: h.n > 1 ? h.n - (k.fewer || 0) : h.n, more: (h.more || 0) + (k.slow || 0), carry: k.shut ? 1 : h.carry }); };   // what was hired for this job makes of the police a stage asks for: fewer to start with, slower to join, fewer through a gate
  function heatOn(h) { h = eased(h); TRAF.ground.make(); TRAF.chase.hold = false; for (let i = 0; i < h.n; i++) police(true); TRAF.chase.heat = h.k || 1; TRAF.chase.cap = JOB_CAP[cur.ch]; S.joinT = h.more || 0; S.near = 1e9; S.hk = -1; say('Police', 1.4, true); chime([196, 233]); }
  function heatOff() { TRAF.calm(); SIREN.set(0); el.heat.style.opacity = 0; }

  // ---- people: the ones a stop is about. They wait on the sidewalk beside where the route ends; once the car has stopped there they come to it, to get in or
  // to take what it has brought; those on board get out and make for the door. Nobody moves while the car does.
  const sideOf = (x, z) => ((x - P.x) * Math.cos(P.h) - (z - P.z) * Math.sin(P.h)) >= 0 ? 1 : -1;      // which side of the car a point is on
  const doorAt = (k, side) => { const f0 = Math.sin(P.h), f1 = Math.cos(P.h), lat = side * (hero.hb.w + 0.42), fore = (k % 2 ? 0.2 : -0.28) * hero.hb.l; return [P.x + f0 * fore + f1 * lat, P.z + f1 * fore - f0 * lat]; };   // where to stand to get in: by the back door, by the front door
  function people() {
    const q = NAV.at(-0.01) || [S.pl.x, S.pl.z, 0], cs = PEDS.curbside(q[0], q[1]), mode = st.ppl[0], n = st.ppl[1] || 0, kind = st.ppl[2]; let bx, bz;
    if (cs && Math.hypot(cs.x - q[0], cs.z - q[1]) > 1.2) { bx = cs.x; bz = cs.z; } else { const h = (q[2] || 0) * D2R; bx = q[0] + Math.cos(h) * 4.4; bz = q[1] - Math.sin(h) * 4.4; }   // (no sidewalk mapped near by: beside the road, on the right of it)
    const d = Math.hypot(q[0] - bx, q[1] - bz) || 1, ux = (q[0] - bx) / d, uz = (q[1] - bz) / d, fh = Math.atan2(ux, uz), looks = FOLK[kind] || FOLK.customer;
    S.door = [bx - ux * 2.8, bz - uz * 2.8];   // (where those who get out make for: on across the sidewalk, away from the street)
    { let s = 0; while (s < d - 0.5 && !onRoad(bx + ux * s, bz + uz * s)) s += 0.25; s = Math.max(0, s - 0.75); bx += ux * s; bz += uz * s; }   // those who wait stand at the curb, where the car will stop, not back against the wall
    S.gc = [bx, bz]; S.pp = 'wait'; S.in = 0; S.bt = 0; S.k = 0; S.hand = 0; S.mode = mode; S.who = kind ? WHO[kind][0] : 'them';
    { const h = (q[2] || 0) * D2R; NAV.endSide((bx - q[0]) * Math.cos(h) - (bz - q[1]) * Math.sin(h) > 0); }   // (the arrows say the side of the street they are really standing on)
    if (mode === 'out') return; tagAt(bx, bz);
    for (let k = 0; k < n; k++) {   // in a row along the sidewalk, facing the street
      const o = (k - (n - 1) / 2) * 0.82, back = (k % 2) * 0.4, p = PEDS.cast({ x: bx + uz * o - ux * back, z: bz - ux * o - uz * back, h: fh, look: looks[k % looks.length], sp: kind === 'crew' || kind === 'contact' ? 3.2 : 2.1, sc: 0.95 + 0.035 * ((k * 7) % 3) });
      if (p) { p.act.home = [p.x, p.z]; S.folk.push(p); }
    }
  }
  function peopleStep(dt) {       // -> true once whatever was to happen at this stop has happened
    const sp = Math.hypot(P.v, P.kl), dG = Math.hypot(P.x - S.gc[0], P.z - S.gc[1]), there = dG < 12.5 || Math.hypot(P.x - beacon.position.x, P.z - beacon.position.z) < 8, mode = S.mode, side = sideOf(S.gc[0], S.gc[1]);
    for (const p of S.folk) if (p.act.on && !p.act.bye) p.act.wave = S.pp === 'wait' && dG < 70;
    if (mode !== 'out') { beacon.visible = dG > 45; tag.position.y = 2.75 + 0.16 * Math.sin(clock * 4); }   // (close to, the light is put out so that they can be seen: the marker over their heads is enough)
    if (S.pp === 'wait') { if (there && sp < 0.7) { S.pp = mode === 'out' ? 'out' : 'come'; S.bt = 0; S.k = 0; tagAt(); if (mode === 'in') say(S.folk.length > 1 ? 'Wait for them' : 'Wait', 1.1); } return false; }
    S.bt += dt;
    if (S.pp === 'come') {        // they walk (the crew runs) to the car: each to a door on their side if they are getting in, to the front window if not
      let left = 0;
      S.folk.forEach((p, k) => {
        if (!p.act.on || p.act.bye) return; left++; if (S.bt < k * 0.45) return; const dq = doorAt(mode === 'in' ? k : 1 - k % 2, side);
        if (Math.hypot(p.x - dq[0], p.z - dq[1]) < 0.65) { if (sp < 1.3) { if (mode === 'in') { aboard.push(p.act.look); PEDS.uncast(p); S.in++; left--; thump(2.2); } else if (!S.hand) { S.hand = 0.9; p.act.face = Math.atan2(P.x - p.x, P.z - p.z); } } }
        else p.act.to = dq;
      });
      if (mode === 'in') return left === 0;
      if (S.hand && (S.hand -= dt) <= 0) { for (const p of S.folk) if (p.act.on) { p.act.bye = true; p.act.to = p.act.home; p.act.wave = false; } return true; }
      return !S.folk.some(p => p.act.on);   // (nobody left standing to take it)
    }
    if (aboard.length && S.bt >= S.k * 0.3) {   // out: one after another, and off to the door
      const dq = doorAt(S.k, side), p = PEDS.cast({ x: dq[0], z: dq[1], h: P.h, look: aboard.shift(), sp: 3.4 }); S.k++; thump(2.2);
      if (p) { p.act.bye = true; p.act.to = S.door; p.act.then = q => PEDS.uncast(q); }
    }
    return !aboard.length && S.bt >= S.k * 0.3 + 0.3;
  }

  // ---- what a card says about a job: what to do, stage by stage, and what whoever it is from expects
  const starsFor = (m, v) => m.rate === 'cargo' ? (v >= m.par[0] ? 3 : v >= m.par[1] ? 2 : 1) : (v <= m.par[0] ? 3 : v <= m.par[1] ? 2 : 1), better = (m, a, b) => m.rate === 'cargo' ? a > b : a < b;
  const what = m => { const s = m.stages.find(q => q.fragile); return s && s.fragile === 'Comfort' ? 'comfortable' : 'intact'; };
  const valueText = (m, v) => m.rate === 'time' ? clockText(v) : m.rate === 'spot' ? pct(v) + ' noticed' : pct(v) + ' ' + what(m);
  const parText = (m, k) => m.rate === 'time' ? clockText(m.par[k]) + ' or quicker' : m.rate === 'spot' ? 'never more than ' + pct(m.par[k]) + ' noticed' : pct(m.par[k]) + ' or more ' + what(m);
  function todo(m) {
    return m.stages.map(s => {
      const secs = typeof s.secs === 'number' ? s.secs : 0, base = s.say || '';
      if (s.t === 'speed' || s.t === 'drift' || s.t === 'wreck') return base + ' within ' + secs + ' seconds.';
      if (s.t === 'tail') return base + '. You have ' + s.find + ' seconds to get to it.';
      if (s.t === 'catch') return base + ': ' + (s.secs.length > 1 ? s.secs.slice(0, -1).join(', ') + ' and ' + s.secs[s.secs.length - 1] : s.secs[0]) + ' seconds' + (s.n > 1 ? ' for them, in that order.' : '.');
      return base + (secs ? ', inside ' + (secs >= 90 ? clockText(secs) : secs + ' seconds') : s.pace ? ', against a clock set by how far it is' : '') + (s.heat ? (secs || s.pace ? ',' : '') + ' with the police after you' : '') + '.';
    });
  }
  function expects(m) {
    const out = (m.expect || []).slice(), ss = m.stages, f = ss.find(s => s.fragile);
    if (m.limit) out.push('The whole job is done inside ' + clockText(m.limit) + '.');
    if (ss.some(s => s.ppl)) out.push('The car stops right beside them. Nobody gets in or out, or takes anything, while it is moving.');
    if (f) out.push(f.fragile === 'Comfort' ? 'A smooth ride: every crash and every curb is felt in the back seat.' : 'The ' + f.fragile.toLowerCase() + ' arrives in one piece: every crash and every curb takes some off it.');
    if (ss.some(s => s.heat)) out.push('You do not get pinned: two seconds boxed in by the police and it is over.');
    if (ss.some(s => s.t === 'gate')) out.push('The gates are open for this job. Follow the route through them.');
    if (m.tough !== 0) out.push('The car comes back. Every crash takes something off it, and a wreck ends the job.');
    const more = CITY.jobNote(m); if (more) out.push(more); out.push('Three stars: ' + parText(m, 0) + '.'); return out;
  }
  const FAILS = { time: ['Out of time', 'The clock ran out.'], busted: ['Busted', 'The police pinned the car and it was over.'], spotted: ['Spotted', 'You got too close and the driver noticed you.'], hit: ['Spotted', 'You ran into the car you were following.'], lost: ['Lost them', 'The car got too far ahead and you lost it.'],
    nofind: ['Lost them', 'You did not get to the car in time.'], broken: ['Ruined', 'It did not survive the trip.'], away: ['Got away', 'The car got away.'], wrecked: ['Wrecked', 'The car took one hit too many.'] };
  const fill = (list, items) => { list.textContent = ''; for (const x of items) { const li = document.createElement('li'); li.textContent = x; list.appendChild(li); } };
  const quote = (p, text, who) => { p.textContent = '“' + text + '”'; const c = document.createElement('cite'); c.textContent = who; p.appendChild(c); };
  function showCut(kind, job) {   // the screen is black. kind 'brief': the job that is about to be driven. 'lost': how the one just played went wrong, what whoever gave it says to that, and the job itself once more, since it still stands. (One that went well goes to the story map: passed, below)
    // lack: the job asks for more engine than the car has in it ([the short of it, the long of it], from 86_city.js). The card says so, and its button leads to Leo's garage instead of onto the street
    const m = LIST[job], was = cur, r = result, B = BOSS[was.boss] || BOSS.Vince, chap = q => 'Chapter ' + (q.ch + 1) + ', ' + CHAPTERS[q.ch] + ' · ', tw = townsOf(m), lack = kind === 'brief' ? CITY.lacks(m) : null;
    cut = { kind, job, lack: !!lack }; el.need.style.display = lack ? '' : 'none'; if (lack) { el.need.firstChild.textContent = lack[0]; el.need.lastChild.textContent = lack[1]; }
    el.res.style.display = kind === 'brief' ? 'none' : '';
    if (kind === 'lost') { const f = FAILS[r.code] || FAILS.time; el.rK.textContent = chap(was) + was.name; el.rT.textContent = f[0]; el.rS.textContent = f[1] + (r.more ? ' ' + r.more : '') + (got(ci) ? '' : ' ' + was.name + ' is not done yet.'); quote(el.rQ, B.fail[r.code] || B.fail.any, was.from.split(',')[0]); }
    el.k.textContent = (kind === 'lost' ? 'The job stands · ' : '') + chap(m) + m.kind;
    el.jt.textContent = m.name; quote(el.q, m.brief, m.from + ' · ' + carText(m) + ' · ' + (tw.length > 2 ? tw.slice(0, -1).join(', ') + ' and ' + tw[tw.length - 1] : tw.join(' to ')) + (m.tod === 'night' ? ', at night' : m.tod === 'day' ? ', by day' : ', at sunset'));
    fill(el.doL, todo(m)); el.exH.textContent = 'What ' + m.from.split(',')[0] + ' expects'; fill(el.exL, expects(m));
    el.goT.textContent = lack ? 'Leo’s garage' : kind === 'brief' ? 'Drive' : 'Try again'; el.back.firstChild.textContent = kind === 'brief' ? 'Not now' : 'Streets';
    el.cut.scrollTop = 0; el.cut.classList.add('show'); document.body.classList.add('missioned'); document.body.classList.remove('cine'); el.msg.classList.remove('show'); el.go.focus({ preventScroll: true });
  }
  function passed() {             // a job that went well: the story map takes it from here (86_city.js), told how it went and what whoever gave it says to that
    const was = cur, r = result, v = r.v, B = BOSS[was.boss] || BOSS.Vince; el.msg.classList.remove('show'); document.body.classList.remove('cine');
    CITY.passed({ i: ci, stars: r.stars, first: r.first, pay: r.pay || 0, quote: B.win[r.stars - 1], who: was.from, tale: r.first && was.tale ? was.tale : '',
      sum: (was.rate === 'time' ? 'Done in ' + clockText(v) : was.rate === 'spot' ? (v < 0.05 ? 'They never noticed a thing' : 'At the worst they were ' + pct(v) + ' of the way to noticing you') : 'It arrived ' + pct(v) + ' ' + what(was)) + (cond < 0.995 && was.tough !== 0 ? ', with the car at ' + pct(cond) : '') + '.'
        + (r.stars < 3 ? ' Three stars: ' + parText(was, 0) + '.' : '') + (r.old && r.best !== v ? ' Your best: ' + valueText(was, r.best) + '.' : '') + (r.pay ? ' It paid $' + r.pay.toLocaleString('en-US') + (r.first ? '.' : ', a fifth of what it paid the first time.') : '') });
  }
  function hideCut() { cut = null; el.cut.classList.remove('show'); }
  function cutGo() {              // the card's own button: on with it
    if (!cut) return; audioKick(); const k = cut.kind, j = cut.job;
    if (cut.lack) { CITY.garage(() => { if (state !== 'card' || !cut) return; if (cur.cop) heroDress(rideOf(cur)); showCut('brief', j); }); return; }   // (to the garage and back: the card is looked at again, and a car that has been changed is put back in its police dress)
    if (k === 'brief') { hideCut(); countIn(); } else begin(j);   // (the screen is black: the job is set up behind it, and its count-in begins as the card clears)
  }

  // ---- starting and stopping
  function again() { if (cur) { const i = ci; FX.fade(() => { if (MODE === 'drive') begin(i); }); } }
  function begin(i, card) {
    if (MODE !== 'drive' || !LIST[i]) return; if (HUNT.on()) HUNT.quit(); if (CHASE.on()) CHASE.quit();
    if (state !== 'off') leave(true); else { todBefore = todName; trafBefore = trafName; }   // (a second go straight after the first still remembers what time of day it was before, and how busy)
    cur = LIST[i]; ci = i; starting = true; if (TOWN.id !== cur.town) { NAV.close(); BIGMAP.close(); const fresh = !TOWNS[cur.town]; useTown(cur.town); if (fresh) WARP.warmUp(); } starting = false;   // (a town nobody has been to yet is built here, behind the black)
    if (cur.tod && todName !== cur.tod) setTOD(cur.tod); if ((cur.traf || trafBefore) !== trafName) setTraffic(cur.traf || trafBefore, true); labels(); heroDress(rideOf(cur));
    const a = spot(cur.at); put(a[0], a[1], a[2]); TRAF.reseed(P.x, P.z, 60); NAV.clear(); NAV.hush(false); TRAF.hooks.gone = gone;
    document.body.classList.add('mission'); el.heat.style.opacity = 0; $('bHome').firstChild.textContent = 'Streets'; for (const k in shown) delete shown[k];
    si = 0; st = null; S = null; clock = 0; cargo = 1; cond = 1; peak = 0; lastCar = null; why = ''; result = null; brakeT = 0; outT = 0; STREET.hold = true; keys.hand = false;
    if (card) { state = 'card'; t = 0; showCut('brief', i); } else { hideCut(); countIn(); } hud();
  }
  function countIn() {            // between black bars: the name of the job, then three, two, one. The camera starts out in front of the car and flies round behind it
    state = 'brief'; t = 3.4; countK = 9; STREET.hold = true; document.body.classList.add('cine'); document.body.classList.remove('missioned'); say(cur.name, 1.15);
    const f0 = Math.sin(P.h), f1 = Math.cos(P.h); camera.position.set(-(P.x + f0 * 8.5 + f1 * 4.4), 1.8, P.z + f1 * 8.5 - f0 * 4.4); camera.lookAt(-P.x, 0.9, P.z); FX.glide(2.9);
  }
  function leave(again) {         // everything a mission has put on the streets is taken off them again
    if (TRAF.chase.n || (st && st.heat)) heatOff(); TRAF.flash(null); marked(null); if (lastCar) TRAF.keep(lastCar, false); if (S && S.car) TRAF.keep(S.car, false); beacon.visible = false; NAV.clear(); SIREN.set(0); STREET.hold = false; el.heat.style.opacity = 0;
    PEDS.uncast(); aboard = []; pend = []; hideCut(); tagAt();
    document.body.classList.remove('mission', 'missioned', 'cine'); el.msg.classList.remove('show'); if (MODE === 'drive') keys.hand = false; st = null; S = null; $('bHome').firstChild.textContent = 'Home';
    if (again) return; heroDress(null); if (todBefore && todName !== todBefore) setTOD(todBefore); todBefore = null; if (trafBefore && trafName !== trafBefore) setTraffic(trafBefore, true); trafBefore = null; labels();
  }
  function quit() { if (state === 'off') return; leave(false); state = 'off'; cur = null; }
  const gone = c => { if (state === 'run' && S && c === S.car) { S.car = null; S.gap = 0.8; } };   // the car being chased has left town: another is picked
  // The town has changed. If the mission sent the car through that gate, it goes on on the far side, and the police who were nearest come through after it
  // (as in a Pursuit, 86_chase.js); anything else is the game itself changing towns, and the mission is over.
  TOWN_HOOKS.push((town, was) => {
    if (starting) return;
    if (state === 'run' && st && S && st.t === 'gate' && town.id === st.town) {
      const nx = cur.stages[si + 1], hot = !!(st.heat && nx && nx.heat); was.x.PEDS.uncast();
      pend = hot ? was.x.TRAF.follow(eased(st.heat).carry || 2).map(q => ({ ti: q.ti, pi: q.pi, lag: 1.7 + q.lag / 15 })).sort((a, b) => a.lag - b.lag) : []; if (!hot) was.x.TRAF.calm();
      for (let i = 1; i < pend.length; i++) pend[i].lag = Math.max(pend[i].lag, pend[i - 1].lag + 0.9);
      came = 0; TRAF.ground.make(); TRAF.hooks.gone = gone; if (beacon.parent) beacon.parent.remove(beacon); tagAt(); S.crossed = true; return;
    }
    quit();
  });
  const shut = g => state !== 'off' && !(state === 'run' && st && st.t === 'gate' && g && g.to === st.town);   // the gates are shut during a mission, but for the one a stage sends the car through

  // ---- stages
  function enter(k) {
    si = k; st = cur.stages[k]; const secs = typeof st.secs === 'number' ? st.secs : 0; S = { t: secs, T: secs, fail: '', beat: 0, folk: [], pp: '', timed: secs > 0 };
    if (st.t === 'goto' || st.t === 'gate') {
      if (st.t === 'gate') { const g = GATES.find(q => q.to === st.town); S.gate = g || null; S.pl = g ? { name: 'Gate to ' + TOWN_INFO[st.town].name, x: g.x - g.f[0] * 18 + g.r[0] * g.lane, z: g.z - g.f[1] * 18 + g.r[1] * g.lane, h: 0, quiet: true, tgt: null } : null; }
      else S.pl = placeOf(st.to);
      if (S.pl) { NAV.go(S.pl); beaconAt(); if (st.ppl) people(); }
      if (st.pace) { const len = NAV.left(); S.t = S.T = Math.round(((len === null ? 600 : len) / st.pace + (st.plus || 12)) / 5) * 5; S.timed = true; }   // (pace: so many meters a second over the route from here, and a little over)
      if (st.heat) { if (TRAF.chase.n) { TRAF.chase.heat = st.heat.k || 1; TRAF.chase.cap = JOB_CAP[cur.ch]; S.joinT = eased(st.heat).more || 0; S.near = 1e9; S.hk = -1; } else heatOn(st.heat); }   // (police already on the car stay on it)
    } else { NAV.clear(); beacon.visible = false; }
    if (st.t === 'tail') { S.phase = 'find'; S.t = S.T = st.find; S.left = st.secs; S.spot = 0; S.lose = 0; S.car = null; S.gap = 0.01; }
    if (st.t === 'catch') { S.n = 0; S.car = null; S.gap = 0.01; S.t = S.T = st.secs[0]; }
    if (st.t === 'drift') S.pts = 0; if (st.t === 'wreck') S.n = 0;
  }
  function stageDone() {
    const nx = cur.stages[si + 1]; tagAt(); if (st.heat && !(nx && nx.heat)) heatOff(); if (st.t === 'tail') { lastCar = S.car; marked(null); } if (st.t === 'catch') TRAF.flash(null);
    chime([784, 988, 1175]); if (st.done) say(st.done, 1.6);
    if (nx) enter(si + 1); else win();
  }
  function stop() { tagAt(); keys.hand = false; brakeT = 0.5; for (const k of ['up', 'down', 'left', 'right']) keys[k] = false; SIREN.set(0); beacon.visible = false; NAV.clear(); marked(null); TRAF.flash(null); }
  function win() {
    const m = cur, v = m.rate === 'time' ? Math.round(clock * 10) / 10 : m.rate === 'spot' ? Math.round(peak * 100) / 100 : Math.round(cargo * 100) / 100, n = starsFor(m, v), old = got(ci), best = old && !better(m, v, old.v) ? old.v : v;
    prog()[m.id] = { s: Math.max(n, old ? old.s : 0), v: best }; STORE.save();
    state = 'won'; stop(); if (TRAF.chase.n) heatOff(); result = { won: true, stars: n, v, best, old: !!old, first: !old, pay: CITY.jobPay(ci, n, !old) };   // (it pays, on the Eastside: 86_city.js)
    outT = 2.3; document.body.classList.add('missioned', 'cine'); say('Mission passed', 2.3); chime([784, 988, 1175, 1568]); hud();   // the bars close in on it; then the screen goes black, and the card comes up
  }
  function fail(code) {
    if (state !== 'run') return; const f = FAILS[code] || FAILS.time; if (code === 'busted') { TRAF.chase.hold = true; P.bump = 1; thump(16); }
    state = 'lost'; stop(); result = { won: false, code, more: CITY.jobLost(cur.id) }; why = code;   // (more: what else it cost, on the Eastside)
    outT = 1.9; document.body.classList.add('missioned', 'cine'); say(f[0], 1.9, true); chime([330, 262, 196]); hud();
  }

  // ---- what the car runs into, and what runs into it
  function hit(car, mine) {       // (told from inside the car's own step: only noted here, and acted on in update)
    if (state !== 'run' || !st || !S) return;
    if (st.t === 'tail' && car === S.car) { if (mine) S.fail = 'hit'; }
    else if (st.t === 'catch' && car === S.car) S.got = car;
  }
  const strike0 = onStrike; onStrike = (speed, car, blow) => { if (state !== 'off') hit(car, true); else if (strike0) strike0(speed, car, blow); };
  const rammed0 = onRammed; onRammed = car => { if (state !== 'off') hit(car, false); else if (rammed0) rammed0(car); };
  onFell = () => { if (state === 'run' && st && st.t === 'wreck') { S.n++; S.beat = 1; } };
  const crash0 = onCrash; onCrash = (kind, power, dist, px, pz, vx, vz) => {   // a blow to the car: to the car itself, and to anything fragile on board
    if (dist === 0 && WARP.busy() && WARP.state().phase !== 3) return;   // (inside a gate the car runs up against the edge of the town while the light takes it: nothing to hear, and nothing broken)
    if (state === 'run' && st && S && dist === 0 && kind !== 'brush') {
      if (st.fragile && power > 1.4) { cargo = Math.max(0, cargo - clamp((power - 1.4) * 0.045, 0.015, 0.5) * (cur.frag || 1)); S.beat = 1; }
      if (cur.tough !== 0 && power > 2.4 && !TEST.misGod) { cond = Math.max(0, cond - clamp((power - 2.4) * 0.015, 0.006, 0.2) * (cur.tough || 1) * hero.tune.ak); if (cond <= 0) S.fail = 'wrecked'; }
    }
    if (crash0) crash0(kind, power, dist, px, pz, vx, vz);
  };
  const curb0 = onCurb; onCurb = (sp, up) => { if (state === 'run' && st && st.fragile && sp > 3 && !WARP.busy()) { cargo = Math.max(0, cargo - (0.004 + 0.003 * (sp - 3)) * (cur.frag || 1)); S.beat = 1; } if (curb0) curb0(sp, up); };   // (each wheel that meets a curb at speed)

  function update(dt) {
    if (state === 'off') return; if (msgT > 0 && (msgT -= dt) <= 0) el.msg.classList.remove('show');
    if (cur.cop && hero.cop) { copT += dt; copStrobe(hero.cop, copState(copT, 0), true, copWash(copT, 0), 0.6 * Math.hypot(P.x + camera.position.x, P.z - camera.position.z)); }   // the light bar of the player's police car
    if ((tidyT -= dt) <= 0) { tidyT = 1; for (const p of PEDS.actors()) if (p.act.on && p.act.bye && !p.act.to && far(p) > 70) PEDS.uncast(p); }   // someone who has had their delivery is taken off the street once the car is well away
    if (state === 'card') return;
    if (state === 'won' || state === 'lost') { if (brakeT > 0 && (brakeT -= dt) <= 0) keys.hand = true; if (outT > 0 && (outT -= dt) <= 0) { if (state === 'won') passed(); else showCut('lost', ci); } return; }
    if (state === 'brief') {
      t -= dt; const k = Math.ceil(t / 0.75); if (t > 0 && k <= 3 && k !== countK) { countK = k; say(String(k), 0.7); chime([440]); }
      if (t <= 0) { state = 'run'; STREET.hold = false; document.body.classList.remove('cine'); chime([523, 784]); say('Go', 1); enter(0); } hud(); return;
    }
    clock += dt; if (S.fail) { fail(S.fail); return; } if (cur.limit && clock > cur.limit) { fail('time'); return; }
    const s = st, timed = S.timed;
    if (s.t === 'goto' || s.t === 'gate') {
      if (timed && (S.t -= dt) <= 0) { fail('time'); return; } if (s.fragile && cargo <= 0) { fail('broken'); return; }
      if (s.heat) {
        if (pend.length) {          // the next one out of the gate behind you
          for (const q of pend) q.lag -= dt;
          if (pend[0].lag <= 0) { if (TRAF.come(pend[0], WARP.inGate())) { pend.shift(); if (!came++) { say('They came through after you', 1.6, true); chime([330, 247]); } } else if ((pend[0].tries = (pend[0].tries || 0) + 1) > 40) pend.shift(); else pend[0].lag = 0.35; }
        }
        if (s.heat.more && TRAF.chase.n < (s.heat.max || 99) && (S.joinT -= dt) <= 0) { if (police(false)) { say(TRAF.chase.n + ' police cars after you', 1.2, true); chime([415, 330]); } S.joinT = eased(s.heat).more; }
        // Busted? Not by a touch, as in a Pursuit: here they ram the car and it can drive on. It is over when one of them has it pinned: up against the car while it is
        // all but standing still, for two seconds in all. (The car as a rod with a skin: carBlocked, 60_car.js)
        if (!WARP.busy() || WARP.state().phase === 3) { const w = hero.hb.w, l = hero.hb.l, sn = Math.sin(P.h), cs = Math.cos(P.h), slow = Math.hypot(P.v, P.kl) < 3; let on = false;
          for (const o of DYN) { if (!o.car || !o.car.ch) continue; const q = clamp((o.x - P.x) * sn + (o.z - P.z) * cs, -0.62 * l, 0.62 * l); if (Math.hypot(o.x - P.x - sn * q, o.z - P.z - cs * q) < o.r + w + 0.45) { on = true; break; } }
          S.pin = on && slow ? (S.pin || 0) + dt : Math.max(0, (S.pin || 0) - dt * 0.6); if (S.pin > 2 && !TEST.chGod) { fail('busted'); return; } }
        let near = 1e9; for (const c of TRAF.cars) if (c.ch) near = Math.min(near, far(c)); S.near = near;
        SIREN.set(near < 300 ? Math.round((0.016 + 0.1 * Math.pow(1 - near / 300, 2)) * 200) / 200 : 0, near < 38);
        const hk = Math.round(clamp(1 - (near - 6) / 30, 0, 1) * 20) / 20; if (hk !== S.hk) { S.hk = hk; el.heat.style.opacity = hk; }
      }
      if (s.t === 'gate') { if (!S.gate || (S.crossed && (!WARP.busy() || WARP.state().phase === 3))) { stageDone(); return; } }   // out of the far gate: the next stage, in the next town
      else if (s.ppl && S.pl) { if (peopleStep(dt)) { stageDone(); return; } }
      else if (!S.pl || NAV.arrived() || Math.hypot(P.x - beacon.position.x, P.z - beacon.position.z) < 7) { stageDone(); return; }
      if (!S.crossed && (S.bt2 = (S.bt2 || 0) - dt) <= 0) { S.bt2 = 0.5; const v = beacon.visible; beaconAt(); if (s.ppl && s.ppl[0] !== 'out') beacon.visible = v; } beacon.material.opacity = 0.5 + 0.15 * Math.sin(clock * 4);
    } else if (s.t === 'speed') {
      if ((S.t -= dt) <= 0) { fail('time'); return; } if (mphNow() >= s.mph) { stageDone(); return; }
    } else if (s.t === 'drift') {
      if ((S.t -= dt) <= 0) { fail('time'); return; } const sp = Math.hypot(P.v, P.kl), a = Math.abs(P.dr);
      if (a > 0.1 && sp > 5) S.pts += 12 * a * (sp + 8) * dt;   // the further sideways and the faster, the more it scores (a slide at 25 mph about 80 points, one at 45 mph about 190)
      if (S.pts >= s.pts) { stageDone(); return; }
    } else if (s.t === 'wreck') {
      if ((S.t -= dt) <= 0) { fail('time'); return; } if (S.beat) { S.beat = 0; chime([523 + 60 * Math.min(S.n, 10)]); } if (S.n >= s.n) { stageDone(); return; }
    } else if (s.t === 'tail') {
      if (S.car && (TRAF.cars.indexOf(S.car) < 0 || S.car.kn || S.car.ch)) { TRAF.keep(S.car, false); marked(null); S.car = null; S.gap = 0.5; if (S.phase === 'tail') say('They switched cars', 1.6, true); S.phase = 'find'; S.t = S.T = s.find; }
      if (!S.car) { if ((S.gap -= dt) <= 0) { S.car = pickCar(45, 130); if (S.car) { TRAF.keep(S.car, true); marked(S.car); S.d = far(S.car); chime([660, 880]); } else S.gap = 1; } }
      else {
        const d = far(S.car), nearD = s.near || 12.5, farD = s.far || 70; S.d = d; mark.position.y = 3.3 + 0.22 * Math.sin(clock * 4);
        if (S.phase === 'find') { if ((S.t -= dt) <= 0) { fail('nofind'); return; } if (d < 50) { S.phase = 'tail'; say('Stay back', 1.4); chime([784, 988]); } }
        else {
          if (d < nearD) S.spot += dt * (0.2 + 0.55 * (1 - d / nearD)); else S.spot = Math.max(0, S.spot - dt * 0.04);   // too close: they begin to notice, the faster the closer
          peak = Math.max(peak, Math.min(1, S.spot)); if (S.spot >= 1) { fail('spotted'); return; }
          if (d > farD) { S.lose += dt; if (S.lose > 7) { fail('lost'); return; } } else { S.lose = Math.max(0, S.lose - dt * 2); S.left -= dt; }   // only the time spent in touch counts
          if (S.left <= 0) { stageDone(); return; }
        }
      }
    } else if (s.t === 'catch') {
      if (S.got && S.got === S.car) {   // caught: the next one, if there is one
        S.got.halt = 5; TRAF.flash(null); S.car = null; S.got = null; S.n++; if (S.n >= s.n) { stageDone(); return; } S.gap = 2.2; chime([784, 988, 1319]); say('Got it', 1.4);
      }
      if (!S.car) {
        if ((S.gap -= dt) <= 0) { const same = s.same && lastCar && TRAF.cars.indexOf(lastCar) >= 0 && !lastCar.kn ? lastCar : null; S.car = same || pickCar(s.near || 50, s.far || 150); lastCar = null;
          if (S.car) { TRAF.keep(S.car, false); TRAF.flash(S.car); S.d = far(S.car); S.t = S.T = s.secs[Math.min(S.n, s.secs.length - 1)]; S.bp = 0; chime([988, 1319]); say(s.n > 1 ? 'Car ' + (S.n + 1) : 'Stop that car', 1.4, s.n === 1); } else S.gap = 1; }
      } else {
        if ((S.t -= dt) <= 0) { fail('away'); return; }
        const late = S.t < 4, per = late ? 0.4 : 0.9, at = (S.T - S.t) % per, pulse = late ? (at < per / 2 ? 1 : 0) : (at < 0.13 || (at > 0.26 && at < 0.39) ? 1 : 0); S.pulse = pulse; TRAF.blink(pulse, 1); S.d = far(S.car);
        const sec = Math.ceil(S.t); if (sec <= 5 && sec !== S.bp) { S.bp = sec; chime([sec <= 2 ? 880 : 660]); }
        if (cur.cop) SIREN.set(0.05, S.d < 28);
      }
      if (cur.cop && !S.car) SIREN.set(0.03, false);
    }
    hud();
  }
  function hud() {
    let big = '–', line = '', w = 0, warn = false, gold = false; const rules = state === 'brief';
    const head = cur.boss + ' · ' + cur.name + (state === 'run' && cur.stages.length > 1 ? ' · ' + (si + 1) + ' of ' + cur.stages.length : '') + (CITY.on() ? ' · ' + CITY.cash() : '');
    if (rules) { big = String(Math.max(1, Math.min(3, Math.ceil(t / 0.75)))); line = cur.goal; }
    else if (state === 'run' && st && S) {
      const s = st, left = S.timed || typeof s.secs === 'number' ? S.t : cur.limit ? cur.limit - clock : null, total = S.timed || typeof s.secs === 'number' ? S.T : cur.limit || 1;
      if (s.t === 'goto' || s.t === 'gate') {
        const d = NAV.left(); big = left !== null ? clockText(left) : d !== null ? NAV.fmt(d) : '–'; line = s.say + (left !== null && d !== null ? ' · ' + NAV.fmt(d) : '');
        if (s.ppl && S.gc) {
          if (S.pp !== 'wait') line = S.mode === 'in' ? S.in + ' of ' + (S.in + S.folk.filter(p => p.act.on).length) + ' in the car. Hold still' : S.mode === 'out' ? 'Everybody out' : 'Handing it over';
          else if (Math.hypot(P.x - S.gc[0], P.z - S.gc[1]) < 24) line = S.mode === 'out' ? 'Stop here and let them out' : 'Stop right beside ' + S.who;
        }
        if (s.heat) { const n = TRAF.chase.n; if (S.pin > 0.25) line = 'They have you pinned. Get moving'; else line += ' · ' + (n === 1 ? 'one police car' : n + ' police cars') + (S.near < 400 ? ', nearest ' + feet(S.near) : ''); warn = S.near < 22; }
        if (s.fragile) { line += ' · ' + s.fragile + ' ' + pct(cargo); w = cargo; gold = true; warn = warn || cargo < 0.3; } else w = left !== null ? left / total : 0;
        if (left !== null && left < 8) warn = true;
      } else if (s.t === 'speed') { const v = mphNow(); big = String(Math.round(v)); line = 'Hit ' + s.mph + ' mph · ' + clockText(S.t) + ' left'; w = v / s.mph; warn = S.t < 8; }
      else if (s.t === 'drift') { big = String(Math.floor(S.pts)); line = 'of ' + s.pts + ' drift points · ' + clockText(S.t) + ' left'; w = S.pts / s.pts; gold = true; warn = S.t < 8; }
      else if (s.t === 'wreck') { big = S.n + ' / ' + s.n; line = 'Knock down signs, lamp posts, bins and small trees · ' + clockText(S.t) + ' left'; w = S.n / s.n; gold = true; warn = S.t < 8; }
      else if (s.t === 'tail') {
        const nearD = s.near || 12.5, farD = s.far || 70;
        if (!S.car) { big = '–'; line = 'Looking for the car'; }
        else if (S.phase === 'find') { big = clockText(S.t); line = 'Get to the marked car · ' + feet(S.d || 0); w = S.t / S.T; warn = S.t < 8; }
        else { big = String(Math.max(0, Math.ceil(S.left))); line = (S.d < nearD ? 'Too close. Drop back' : S.d > farD ? 'Too far. Catch up' : 'Good. Hold it there') + ' · ' + feet(S.d) + ' · noticed ' + pct(Math.min(1, S.spot)); w = Math.min(1, S.spot); warn = S.spot > 0.55 || S.d > farD; }
      } else if (s.t === 'catch') {
        if (!S.car) { big = '–'; line = S.n ? 'Got it. Here comes the next one' : 'Waiting for the car'; }
        else { big = Math.max(0, S.t).toFixed(1); line = 'Ram the flashing car' + (s.n > 1 ? ' · ' + (S.n + 1) + ' of ' + s.n : '') + ' · ' + feet(S.d || 0); w = S.t / S.T; warn = S.t < 4; }
      }
      if (cond < 0.995 && cur.tough !== 0) { line += ' · car ' + pct(cond); if (cond < 0.25) warn = true; }
    }
    const wp = Math.round(clamp(w, 0, 1) * 100);
    if (head !== shown.n) { el.n.textContent = head; shown.n = head; } if (big !== shown.t) { el.t.textContent = big; shown.t = big; } if (line !== shown.l) { el.l.textContent = line; shown.l = line; }
    if (wp !== shown.w) { el.bar.style.width = wp + '%'; shown.w = wp; } if (warn !== shown.warn) { el.tm.classList.toggle('warn', warn); shown.warn = warn; } if (gold !== shown.gold) { el.tm.classList.toggle('gold', gold); shown.gold = gold; } if (rules !== shown.rules) { el.tm.classList.toggle('rules', rules); shown.rules = rules; }
  }
  function mini(g, W, cy, k) {    // on the little map: the car that is being followed or chased, held at the rim when it is off it
    if (state !== 'run' || !S || !S.car || (st.t !== 'tail' && st.t !== 'catch')) return; const c0 = S.car;
    const dx = (MAPIMG.X(c0.x) - MAPIMG.X(P.x)) * k, dy = (MAPIMG.Y(c0.z) - MAPIMG.Y(P.z)) * k, c = Math.cos(P.h), s = Math.sin(P.h);
    let x = W / 2 + dx * c + dy * s, y = cy - dx * s + dy * c; const ox = x - W / 2, oy = y - W / 2, r = Math.hypot(ox, oy), lim = W / 2 - 24; if (r > lim) { x = W / 2 + ox / r * lim; y = W / 2 + oy / r * lim; }
    const lit = st.t === 'catch' && S.pulse, rad = lit ? 15 : 11; if (lit) { g.fillStyle = 'rgba(255,214,61,.35)'; g.beginPath(); g.arc(x, y, rad + 11, 0, 6.283); g.fill(); }
    g.fillStyle = lit ? '#fff6c2' : '#ffd23d'; g.strokeStyle = '#15181d'; g.lineWidth = 3.5; g.beginPath(); g.arc(x, y, rad, 0, 6.283); g.fill(); g.stroke();
  }
  function out() { if (!CITY.jobOver()) quit(); }   // back to the streets, where the car is: the Eastside takes it from there
  function key(e) {               // the keys while a card is up: Enter (or Space) goes on, R plays a job that went wrong again, Esc goes back to the streets. On the way to a card (or to the story map), they bring it up at once
    if (e.repeat) return; const enter = e.code === 'Enter' || e.code === 'NumpadEnter' || e.code === 'Space';
    if (!cut) { if (enter || e.code === 'Escape') { if (outT > 0) outT = 0.001; e.preventDefault(); } return; }
    if (e.code === 'Escape') out(); else if (enter) { if (e.target && e.target.tagName === 'BUTTON') return; cutGo(); } else if (e.code === 'KeyR' && cut.kind !== 'brief') { audioKick(); begin(ci); } else return; e.preventDefault();
  }
  el.go.addEventListener('click', cutGo); el.back.addEventListener('click', out);
  return { LIST, CHAPTERS, stars: id => { const g = prog()[id]; return g ? g.s : 0; }, where: i => spot(LIST[i].at), spot, begin, again, quit, out, update, mini, key, shut, cutGo, on: () => state !== 'off', done: () => !!cut || state === 'won' || state === 'lost',
    beaconPos: () => [beacon.position.x, beacon.position.z], state: () => ({ state, i: ci, id: cur ? cur.id : '', stage: si, type: st ? st.t : '', t: S ? +(+S.t).toFixed(1) : +t.toFixed(1), clock: +clock.toFixed(1), cargo: +cargo.toFixed(2), cond: +cond.toFixed(2), aboard: aboard.length, pp: S ? S.pp || '' : '', inCar: S && S.in ? S.in : 0, cut: cut ? cut.kind : '', job: cut ? cut.job : -1, pend: pend.length, crossed: !!(S && S.crossed), peak: +peak.toFixed(2), pts: S && S.pts ? Math.round(S.pts) : 0, n: S && S.n ? S.n : 0, phase: S ? S.phase || '' : '', spot: S && S.spot ? +S.spot.toFixed(2) : 0, left: S && S.left !== undefined ? +S.left.toFixed(1) : 0, d: S && S.d ? Math.round(S.d) : 0, police: TRAF.chase.n, why, result, car: S && S.car ? S.car.id : 0, town: TOWN.id, tod: todName, ride: hero.tune.engine }), peek: () => S && S.car, pin: () => S && S.pin || 0 };
})();
