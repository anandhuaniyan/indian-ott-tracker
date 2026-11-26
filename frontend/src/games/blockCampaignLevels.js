// Fixed, hand-authored chambers. Symbols are documented in blockCampaignEngine.
const chamber = (id,name,tier,purpose,hint,rows) => Object.freeze({id,name,tier,purpose,hint,rows:Object.freeze(rows)});
export const BLOCK_LEVELS = Object.freeze([
 chamber('first-light','First Light','Beginner','Movement and exit','Follow the clear corridor to the exit.', ['#######','#@...G#','#######']),
 chamber('corners','Around the Corner','Beginner','Turning around walls','The lower passage connects the two sides.', ['#######','#@.#.G#','#..#..#','#.....#','#######']),
 chamber('brass','Brass Promise','Beginner','First key and matching lock','Pick up the hexagonal gold key before crossing its lock.', ['########','#@.k.KG#','########']),
 chamber('detour','The Key Alcove','Beginner','Retrieve key before gate','Visit the lower alcove before the gold lock.', ['########','#@...KG#','###.####','#..k...#','########']),
 chamber('rune-path','A Little Extra','Beginner','Optional rune detour','The diamond rune is optional; return to the main path afterward.', ['########','#@.k.KG#','##.#####','#.*....#','########']),
 chamber('blue','Sapphire Passage','Beginner','Blue circle key','The circle key opens only the circle-marked gate.', ['########','#@.b.BG#','########']),
 chamber('red','Crimson Gallery','Beginner','Red triangle key','Go around the central wall to reach the triangle key.', ['########','#@.#.RG#','#..#.###','#..r.###','########']),
 chamber('two-seals','Two Seals','Beginner','Sequence two key types','Collect the blue key, then the red one beyond the blue gate.', ['##########','#@b.B.rRG#','##########']),
 chamber('switch','The First Circuit','Intermediate','Persistent toggle switch','Step onto the square switch to open the striped circuit gate.', ['########','#@.s.TG#','########']),
 chamber('switch-return','Return Circuit','Intermediate','Switch detour','Visit the switch alcove once, then return to the striped gate.', ['########','#@...TG#','###.####','#..s...#','########']),
 chamber('lock-circuit','Lock and Circuit','Intermediate','Key plus switch ordering','The blue gate leads to the switch that opens the exit passage.', ['##########','#@b.Bs.TG#','##########']),
 chamber('switch-loop','Circuit Loop','Intermediate','Avoid toggling twice','Turn the circuit on, then use the lower route without stepping on it again.', ['########','#@s.#TG#','#...#..#','#......#','########']),
 chamber('first-crate','Cargo Corridor','Intermediate','First block push','Push the crate past the exit alcove, then turn down. You cannot pull it back.', ['########','#@.$...#','#####G##','########']),
 chamber('crate-turn','Room to Turn','Intermediate','Reposition around crate','Push the crate right, then walk around it through the lower row.', ['########','#@.$..G#','#......#','########']),
 chamber('plate','Hold the Bridge','Intermediate','Block holds pressure plate','Push the crate onto the ring plate. It must stay there while you cross.', ['########','#@.$p###','#...#PG#','#.....##','########']),
 chamber('plate-route','The Long Bridge','Intermediate','Pressure route planning','Hold the plate with the crate, then take the lower route to the ring gate.', ['#########','#@.$p####','#....#PG#','#......##','#########']),
 chamber('gold-cargo','Golden Cargo','Advanced','Key and block-held bridge','Secure the ring plate with the crate; take the gold key before its lock.', ['##########','#@.$p#####','#...#PkKG#','#.....####','##########']),
 chamber('two-colours','Crossed Colours','Advanced','Two key detours','The circle and triangle keys are in separate alcoves; collect both before the locks.', ['#########','#@..B.RG#','##.######','#b...r..#','#########']),
 chamber('triple','Three Signatures','Advanced','Three distinct locks','Each lock has its own shape. Gather each matching key in order.', ['############','#@bB.rR.kKG#','############']),
 chamber('one-way','Eastbound','Advanced','One-way departure','Once on an east arrow, your next move must be east.', ['#########','#@.>..kG#','#########']),
 chamber('arrow-bend','Bent Current','Advanced','One-way sequence','The down arrow takes you into the lower passage. Approach the gold key from below before its lock.', ['#########','#@.v#kKG#','###.#.###','#..>..###','#########']),
 chamber('rune-switch','Circuit Treasure','Advanced','Rune with toggle planning','The rune alcove is optional. Open the circuit only once on your way out.', ['#########','#@..s.TG#','##.######','#.*.....#','#########']),
 chamber('crate-key','Hidden Sapphire','Advanced','Crate access to key','Push the crate past the blue exit alcove. Collect the circle key as you push.', ['#########','#@.$b...#','######B##','######G##','#########']),
 chamber('plate-rune','Bridge Keepsake','Advanced','Pressure with optional detour','Keep the crate on its plate while visiting the lower rune and reaching the exit.', ['#########','#@.$p####','#....#PG#','#..*...##','#########']),
 chamber('circuit-bridge','Circuit and Bridge','Expert','Two independent gate systems','The switch controls stripes; the crate-held plate controls rings. Both are needed.', ['##########','#@s.$p####','#....#PTG#','#......###','##########']),
 chamber('triple-detour','Three Key Vault','Expert','Collect three keys across alcoves','Gather the three shaped keys in the lower gallery before attempting the vault.', ['###########','#@...B.RKG#','##.########','#b..r..k..#','###########']),
 chamber('arrow-vault','Current Vault','Expert','Forced path then ordered locks','Take the down current to the lower corridor. Collect the keys before the last three locks.', ['###########','#@.v###RKG#','###.###.###','#..>bB.rk.#','###########']),
 chamber('double-cargo','Two Loads','Expert','Hold two pressure plates simultaneously','Both ring plates must remain occupied. Move the left crate upward, then the right crate east.', ['##########','#...p....#','#..$.$p###','#@...#PG##','#......###','##########']),
 chamber('rune-vault','The Keepsake Vault','Expert','Optional rune plus three locks','Choose whether to detour for the rune before crossing the three locks.', ['############','#@bB.rR.kKG#','##.#########','#.*........#','############']),
 chamber('last-chamber','The Last Chamber','Expert','Layered plate, toggle and shaped locks','Hold the ring plate, turn on the striped circuit, then collect the three keys in the vault.', ['#############','#@s.$p#######','#....#PTbBrR#','#......####k#','###########K#','###########G#','#############']),
]);
// Checked-in deterministic intended traces. U/R/D/L are single confirmed moves.
export const BLOCK_SOLUTIONS=Object.freeze([
 'RRRR','RDDRRUUR','RRRRR','RRDDUURRR','RRRRR','RRRRR','RDDRRUURR','RRRRRRR',
 'RRRRR','RRDDUURRR','RRRRRRR','RRDDRRUUR','RRRRD','RRRDRRU','RRDDRRUR','RRDRDRRUR',
 'RRDDRRURRR','RDDRRRLLLLRUURRRRR','RRRRRRRRR','RRRRRR','RRDDRRUURR','RRRRRR','RRRRRDD','RRDRDRRUR',
 'RRRDDRRURR','RDDRRRRRLLLLLLRUURRRRRRR','RRDDRRRRRLUURR','URRDRURLDDRRUR','RRRRRRRRR','RRRDDRRURRRRRDDD',
]);
export const BLOCK_BONUS_SOLUTIONS=Object.freeze({'rune-path':'RDDUURRRR','rune-switch':'RDDUURRRRR','plate-rune':'RRDDRRRUR','rune-vault':'RDDUURRRRRRRR'});
