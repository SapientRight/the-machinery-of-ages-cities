// Test copy only. Counts what is really in the world: containers, spawners, villagers and the infected around a survival player.
const $LootTable = Java.loadClass('net.minecraft.world.level.storage.loot.LootTable')
const CHECKS = JsonIO.read('kubejs/config/city_checks.json').checks
// A container whose loot table does not exist is silently empty for the player.
let noTable = (server, key) => String(server.reloadableRegistries().getLootTable(key)) == String($LootTable.EMPTY)
let ck = 0, ckAt = 0, ckSpot = null, ckFrom = null, ckLate = 0
function census(player) {
  let level = player.level, cx = Math.floor(player.x / 16), cz = Math.floor(player.z / 16)
  let c = { spawners: 0, containers: 0, filled: 0, noTable: 0, other: 0, kinds: {}, loot: {} }
  for (let dx = -7; dx <= 7; dx++) for (let dz = -7; dz <= 7; dz++) {
    level.getChunk(cx + dx, cz + dz).getBlockEntities().values().forEach(e => {
      if (e.getBlockPos().getY() < player.y - 14) return
      let name = String(e.getType().builtInRegistryHolder().key().location())
      c.kinds[name] = (c.kinds[name] || 0) + 1
      if (name == 'minecraft:mob_spawner') c.spawners++
      else if (e.getLootTable) { c.containers++; if (e.getLootTable()) { c.filled++; if (noTable(level.getServer(), e.getLootTable())) c.noTable++; e.unpackLootTable(null); for (let i = 0; i < e.getContainerSize(); i++) { let it = e.getItem(i); if (!it.isEmpty()) { let k = String(it.id); c.loot[k] = (c.loot[k] || 0) + it.count } } } }
      else c.other++
    })
  }
  return JSON.stringify(c)
}
ServerEvents.tick(event => {
  let server = event.server
  let player = server.playerList.players.isEmpty() ? null : server.playerList.players.get(0)
  if (!player || !server.persistentData.getBoolean('cityShotsDone')) return
  let n = player.username, run = c => server.runCommandSilent(c), s = CHECKS[ckAt]
  if (!s) { if (ck != -1) { ck = -1; ['#minecraft:village', '#cityprobe:mixed', 'minecraft:trial_chambers'].forEach(q => { let t = Date.now(); server.runCommand('locate structure ' + q); console.info('CHECK LOCATE ' + q + ' ' + (Date.now() - t) + ' ms') }); run(`execute as ${n} run cities stats`); console.info('CHECK DONE') } return }
  ck++
  if (ck == 1) { ckFrom = [player.x, player.z]; ckLate = 0; run(`gamemode spectator ${n}`); run(`execute as ${n} at ${n} run cities tp ${s.tier}${s.style ? ' ' + s.style : ''}`) }
  if (ckFrom) {
    if (Math.abs(player.x - ckFrom[0]) + Math.abs(player.z - ckFrom[1]) < 100 && ++ckLate < 400) return
    ckFrom = null
    ck = 2
  }
  // Cable test: one lamp is wired to a running generator, the other one is not.
  if (ckAt == 0 && ck >= 270 && ck <= 295) {
    if (ck == 270) ckSpot = [Math.floor(player.x), Math.floor(player.y) + 40, Math.floor(player.z)]
    let [x, y, z] = ckSpot
    if (ck == 270) { run(`setblock ${x} ${y} ${z} refurbished_furniture:light_electricity_generator`); run(`setblock ${x + 2} ${y} ${z} refurbished_furniture:light_ceiling_light`); run(`setblock ${x + 4} ${y} ${z} refurbished_furniture:light_ceiling_light`) }
    let be = dx => player.level.getBlockEntity(new BlockPos(x + dx, y, z))
    if (ck == 275) { be(0).addEnergy(4000); be(0).togglePower(); console.info('CHECK POWER connected ' + be(0).connectToNode(be(2))) }
    if (ck == 295) { console.info('CHECK POWER generator ' + be(0).isNodePowered() + ' wired lamp ' + be(2).isNodePowered() + ' loose lamp ' + be(4).isNodePowered()); run(`fill ${x} ${y} ${z} ${x + 4} ${y} ${z} air`) }
  }
  if (ck == 300) {
    console.info('CHECK ' + s.name + ' ' + census(player))
    let mobs = {}
    player.level.getEntities().forEach(e => { if (e.distanceToSqr(player) < 14400) { let t = String(e.type); mobs[t] = (mobs[t] || 0) + 1 } })
    console.info('CHECK ' + s.name + ' entities ' + JSON.stringify(mobs))
  }
  if (ck == 300 && s.threat) {
    ;['gamerule doMobSpawning true', 'time set ' + (s.time || 18000), 'difficulty hard', `gamemode survival ${n}`, `effect give ${n} minecraft:resistance infinite 4 true`, `effect give ${n} minecraft:saturation infinite 4 true`].forEach(run)
  }
  if (s.threat && ck > 300 && ck % 200 == 0) {
    let z = 0, all = 0
    player.level.getEntities().forEach(e => { if (e.distanceToSqr(player) < 3136) { if (String(e.type) == 'minecraft:zombie') z++; else if (e.monster) all++ } })
    console.info('CHECK ' + s.name + ' second ' + ((ck - 300) / 20).toFixed(0) + ' zombies ' + z + ' other monsters ' + all + ' hp ' + player.health + ' tick ' + (server.getAverageTickTimeNanos() / 1e6).toFixed(1))
  }
  if (ck == (s.threat ? 1500 : 320)) { ck = 0; ckAt++; run('kill @e[type=minecraft:zombie]'); run('gamerule doMobSpawning false') }
})
