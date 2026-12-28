// Test copy only. Visits settlements, takes pictures and writes measurements to the log.
const SHOTS = JsonIO.read('kubejs/config/city_shots.json').shots
let cp = 0, cpShot = 0, cpWait = 0, cpStarted = false, cpBase = null, cpFrom = null, cpLate = 0
ServerEvents.tick(event => {
  let server = event.server
  let player = server.playerList.players.isEmpty() ? null : server.playerList.players.get(0)
  if (!player) return
  let run = c => server.runCommandSilent(c)
  let n = player.username
  if (!cpStarted) {
    cpStarted = true
    ;['gamerule doMobSpawning false', 'gamerule doDaylightCycle false', 'gamerule doWeatherCycle false', 'weather clear', 'time set 3000', `gamemode spectator ${n}`].forEach(run)
    cpWait = 100
    return
  }
  if (cpWait > 0) { cpWait--; return }
  cp++
  let s = SHOTS[cpShot]
  if (!s) { if (cp == 1) { run(`execute as ${n} run cities stats`); console.info('CITY DONE'); server.persistentData.putBoolean('cityShotsDone', true) } return }
  if (cp == 1) {
    console.info('CITY GO ' + s.name)
    let t0 = Date.now()
    cpFrom = s.tier ? [player.x, player.z] : null
    if (s.tier) run(`execute as ${n} at ${n} run cities tp ${s.tier}${s.style ? ' ' + s.style : ''}`)
    if (!cpBase) cpBase = [player.x, player.y, player.z]
    console.info('CITY ASKED ' + s.name + ', the command held the game for ' + (Date.now() - t0) + ' ms')
    cpLate = 0
  }
  // The search and the first chunks are worked out in the background; the player arrives later.
  if (cpFrom) {
    if (Math.abs(player.x - cpFrom[0]) + Math.abs(player.z - cpFrom[1]) < 100 && ++cpLate < 1200) return
    cpFrom = null
    cp = 2
    cpBase = [player.x, player.y, player.z]
    console.info('CITY FOUND ' + s.name + ' ' + cpBase.map(v => v.toFixed(0)).join(' ') + ' after ' + cpLate + ' ticks')
  }
  if (cp == 5 || cp == 60 || cp > (s.wait || 500) - 40) run(`tp ${n} ${cpBase[0] + s.x} ${cpBase[1] + s.y} ${cpBase[2] + s.z} ${s.yaw} ${s.pitch}`)
  if (cp == 3 && s.commands) s.commands.forEach(c => run(`execute as ${n} at ${n} run ${c}`))
  if (cp == (s.wait || 500)) {
    console.info('CITY AT ' + s.name + ' ' + player.x.toFixed(0) + ' ' + player.y.toFixed(0) + ' ' + player.z.toFixed(0) + ' tick ' + (server.getAverageTickTimeNanos() / 1e6).toFixed(1) + ' ms')
    player.sendData('city_shot', { name: s.name })
  }
  if (cp == (s.wait || 500) + 15) { cp = 0; cpShot++ }
})