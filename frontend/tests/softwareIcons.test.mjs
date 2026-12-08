import assert from "node:assert/strict"
import { after, before, test } from "node:test"
import { createServer } from "vite"

let server
let getSoftwareIconSources

before(async () => {
  server = await createServer({ server: { middlewareMode: true }, appType: "custom" })
  ;({ getSoftwareIconSources } = await server.ssrLoadModule("/src/components/softwareIcons.ts"))
})

after(async () => {
  await server?.close()
})

function sources(name, host_name = null, icon_url = null) {
  return getSoftwareIconSources({ name, host_name, icon_url, label: name })
}

test("exact group and aliases take precedence over host and AYON icons", () => {
  assert.deepEqual(sources("nukex/15", "nuke", "/api/icon"), [
    "/src/assets/software/nukex.png", "/api/icon",
  ])
  assert.deepEqual(sources("adsk_3dsmax/2025"), ["/src/assets/software/max.png"])
  assert.deepEqual(sources("unreal/5"), ["/src/assets/software/ue4.png"])
  assert.deepEqual(sources("nukeassist/15"), ["/src/assets/software/nuke.png"])
})

test("known hosts provide a logo for unmatched groups", () => {
  assert.deepEqual(sources("studio_maya/2025", "maya"), [
    "/src/assets/software/maya.png",
  ])
})

test("unknown groups and hosts keep AYON fallback or no source", () => {
  assert.deepEqual(sources("custom/1", "unknown", "/api/icon"), ["/api/icon"])
  assert.deepEqual(sources("constructor/1"), [])
  assert.deepEqual(sources("unknown/1"), [])
})
