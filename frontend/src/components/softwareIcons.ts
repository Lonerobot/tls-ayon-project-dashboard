import type { ProjectSoftwareItem } from "../models/dashboard"

const assets = import.meta.glob<string>("../assets/software/*.png", {
  eager: true,
  query: "?url",
  import: "default",
})

const icons = new Map(
  Object.entries(assets).map(([path, url]) => [
    path.slice(path.lastIndexOf("/") + 1, -4),
    url,
  ])
)

const groupAliases = new Map([
  ["adsk_3dsmax", "max"],
  ["nukeassist", "nuke"],
  ["unreal", "ue4"],
])

const hostIcons = new Map([
  ["aftereffects", "aftereffects"],
  ["blender", "blender"],
  ["harmony", "harmony"],
  ["hiero", "hiero"],
  ["houdini", "houdini"],
  ["max", "max"],
  ["maya", "maya"],
  ["nuke", "nuke"],
  ["photoshop", "photoshop"],
  ["premiere", "premiere"],
  ["resolve", "resolve"],
  ["substancedesigner", "substancedesigner"],
  ["substancepainter", "substancepainter"],
  ["tvpaint", "tvpaint"],
  ["unreal", "ue4"],
])

export function getSoftwareIconSources(item: ProjectSoftwareItem): string[] {
  const group = item.name.split("/", 1)[0].toLowerCase()
  const iconName = groupAliases.get(group) ?? group
  const hostIcon = item.host_name ? hostIcons.get(item.host_name.toLowerCase()) : undefined
  const localIcon = icons.get(iconName) ?? (hostIcon ? icons.get(hostIcon) : undefined)
  return [...new Set([localIcon, item.icon_url].filter((url): url is string => !!url))]
}
