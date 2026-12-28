// Test copy only. Shows a building, changes one block, saves it, reloads and looks whether the change is used.
const SAVE_AT = [0, 180, 0]
ServerEvents.tick(event => {
  let server = event.server, data = server.persistentData, player = server.playerList.players.isEmpty() ? null : server.playerList.players.get(0)
  if (!player || !data.getBoolean('cityShotsDone')) return
  let stage = data.getInt('citySave')
  if (stage > 400) return
  data.putInt('citySave', stage + 1)
  let level = server.overworld(), [x, y, z] = SAVE_AT, at = `execute positioned ${x} ${y} ${z} run cities show small_aegean_flats 3`
  let box = JsonIO.read('kubejs/config/city_save.json'), low = !box ? '' : `${x} ${y - 1 - box.sink} ${z + 10}`, high = !box ? '' : `${x + box.w - 1} ${y - 2 - box.sink + box.h} ${z + 9 + box.d}`
  if (!box) return
  let mark = [x + box.mark[0], y - 1 - box.sink + box.mark[1], z + 10 + box.mark[2]], seen = () => String(level.getBlock(mark[0], mark[1], mark[2]).id)
  if (stage == 0) { server.runCommandSilent(`forceload add ${x - 16} ${z - 16} ${x + 64} ${z + 64}`) }
  if (stage == 60) {
    server.runCommand(at)
    console.info('CHECK SAVE before ' + seen())
    server.runCommand(`setblock ${mark.join(' ')} minecraft:gold_block`)
    server.runCommand(`cities save small_aegean_flats base ${low} ${high}`)
    server.runCommand(`cities save probe_house base ${low} ${high}`)
    server.runCommand(`fill ${low} ${high} minecraft:air`)
    console.info('CHECK SAVE cleared ' + seen())
    server.runCommand('reload')
  }
  if (stage == 400) {
    server.runCommand(at)
    console.info('CHECK SAVE after reload ' + seen())
    console.info('CHECK DONE')
  }
})