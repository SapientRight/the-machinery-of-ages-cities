// Test copy only. Takes the pictures the server script asks for and averages the frame rate over the last seconds.
const CityShot = Java.loadClass('net.minecraft.client.Screenshot')
let cityFps = [], cityTicks = 0
ClientEvents.tick(event => {
  if (!Client.player || ++cityTicks % 20 != 0) return
  cityFps.push(Client.getFps())
  if (cityFps.length > 6) cityFps.shift()
})
NetworkEvents.dataReceived('city_shot', event => {
  let mc = Client
  let shotName = String(event.data.getString('name'))
  let sum = 0
  cityFps.forEach(f => sum += f)
  console.info('CITY FPS ' + shotName + ' average ' + (sum / cityFps.length).toFixed(0) + ' lowest ' + Math.min.apply(null, cityFps))
  let kinds = {}, total = 0, r = mc.options.renderDistance().get(), at = mc.player.chunkPosition()
  for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) {
    let chunk = mc.level.getChunk(at.x + dx, at.z + dz)
    chunk.getBlockEntities().values().forEach(be => { let id = String(be.blockState.block.id); kinds[id] = (kinds[id] || 0) + 1; total++ })
  }
  let top = Object.keys(kinds).sort((a, b) => kinds[b] - kinds[a]).slice(0, 14).map(k => k + ' ' + kinds[k]).join(', ')
  let mobs = 0
  mc.level.entitiesForRendering().forEach(e => mobs++)
  console.info('CITY LOAD ' + shotName + ' block entities ' + total + ' (' + top + ') entities ' + mobs + ' sleeping ' + Java.loadClass('dev.tmoa.cities.client.SleepingFurniture').count() + ' sections ' + mc.levelRenderer.getSectionStatistics())
  mc.options.hideGui = true
  CityShot.grab(mc.gameDirectory, 'city_' + shotName + '.png', mc.getMainRenderTarget(), c => {})
})