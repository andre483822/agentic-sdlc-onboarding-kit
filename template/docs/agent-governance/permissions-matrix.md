# Permissions matrix (configure in real platforms)
| Action | BA/Lead agent | Developer agent | Reviewer agent | Human |
|---|---|---|---|---|
| Create/refine backlog ticket | If approved | No by default | No | Yes |
| Approve Ready for Delivery | NEVER | NEVER | NEVER | YES |
| Create task branch | No by default | If approved | No | Yes |
| Write ticket-named design/plan on task branch | No by default | If approved | Read | Yes |
| Approve plan when review required | NEVER | NEVER | NEVER | YES |
| Implement approved plan on task branch | No | If approved | No | Yes |
| Transition In Progress/Blocked/In Review-Test | No | If approved | Review comments only | Yes |
| Approve/merge/deploy/Done | NEVER | NEVER | NEVER | YES / specifically approved automation |

Record actual identities, permissions, scope, audit, secrets rotation and exceptions. Ensure alternate connectors cannot bypass human gates.
