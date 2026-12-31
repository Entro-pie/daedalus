# Daedalus · 4 qubes · complete

Configured links only. Live routing, VPN and backup status are not tested.

| Qube | Class | Template | NetVM | Origin | Role |
|---|---|---|---|---|---|
| node-0001 | AppVM | node-0003 | node-0004 | explicit | vault |
| node-0002 | AppVM | node-0003 | node-0004 | inherited | - |
| node-0003 | TemplateVM | - | - | explicit | - |
| node-0004 | AppVM | node-0003 | node-0002 | explicit | - |

## Diagnostics

- error vault_connected node-0001 (node-0004)
- error not_a_provider node-0004 (node-0002)
- review backup_excluded node-0004
- error network_cycle node-0002 (node-0002 -> node-0004 -> node-0002)

## Network dependencies

```mermaid
flowchart TD
  q0["node-0001"]
  q1["node-0002"]
  q2["node-0003"]
  q3["node-0004"]
  q0 --> q3
  q1 --> q3
  q3 --> q1
```

## Template dependencies

```mermaid
flowchart TD
  q0["node-0001"]
  q1["node-0002"]
  q2["node-0003"]
  q3["node-0004"]
  q0 --> q2
  q1 --> q2
  q3 --> q2
```
