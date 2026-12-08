import { useState } from "react"
import styled from "styled-components"
import { Icon } from "@ynput/ayon-react-components"

import type { ProjectSoftwareItem } from "../models/dashboard"
import { getSoftwareIconSources } from "./softwareIcons"

const Callout = styled.aside`
  background-color: var(--md-sys-color-surface-container-low);
  border-radius: var(--border-radius);
  padding: var(--padding-m);
`

const Title = styled.h3`
  font-size: var(--font-size-s);
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--md-sys-color-on-surface-variant);
  margin: 0 0 var(--padding-s);
`

const List = styled.ul`
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: var(--padding-s);
`

const Entry = styled.li`
  display: flex;
  align-items: center;
  gap: var(--padding-s);
  font-size: var(--font-size-m);
  color: var(--md-sys-color-on-surface);
  overflow-wrap: anywhere;

  img, .icon {
    flex: 0 0 16px;
    width: 16px;
    height: 16px;
    font-size: 16px;
  }
`

function SoftwareIcon({ item }: { item: ProjectSoftwareItem }) {
  const [failedUrls, setFailedUrls] = useState<string[]>([])
  const url = getSoftwareIconSources(item).find((source) => !failedUrls.includes(source))
  if (!url) return <Icon icon="apps" />
  return <img src={url} alt="" onError={() => setFailedUrls((failed) => [...failed, url])} />
}

const ProjectSoftware = ({ software }: { software: ProjectSoftwareItem[] }) => {
  if (!software.length) return null

  const sorted = [...software].sort((a, b) =>
    a.label.localeCompare(b.label, undefined, { sensitivity: "base", numeric: true })
  )

  return (
    <Callout>
      <Title>Project Software</Title>
      <List>
        {sorted.map((item, index) => (
          <Entry key={`${item.name}-${index}`}>
            <SoftwareIcon item={item} />
            <span>{item.label}</span>
          </Entry>
        ))}
      </List>
    </Callout>
  )
}

export default ProjectSoftware
