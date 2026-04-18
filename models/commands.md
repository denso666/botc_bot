## Story teller

### Session management

`/newgame`
Create a new session. Bot replies with a unique session code.
> → Bot: "Session ABC123 created. Players can join by sending: /join ABC123 [name]"

`/endgame`
Close the session. All players are notified the game has ended.

`/players`
List all players currently in the session with their names.

`/distribution`
Show the recommended role distribution for the current player count.
> → "10 players: 1 Demon, 2 Minions, 1 Outsider, 6 Townsfolk"

### Role assignment

`/assign [name] [role]`
Assign a role to a player. The player receives a private message with their role info.
> → /assign Felipe Librarian

`/unassign [name]`
Remove role from a player (e.g. to reassign).
> → /unassign Felipe

`/roles`
Show all assigned roles in the current session (only visible to Storyteller).

### Messaging

`/tell [name] [message]`
Send a private message to a specific player from the bot.
> → /tell John There are 2 pairs of evil players

`/broadcast [message]`
Send a message to all players in the session simultaneously.
> → /broadcast The night phase has begun. Close your eyes.

## Players

### Session
`/join [code] [name]`
Join an active session using the code provided by the Storyteller.
> → /join ABC123 Felipe

`/leave`
Leave the current session.

### Information
`/myrole`
Re-send your assigned role info privately (in case you need a reminder).

`/players`
Show the number of players in the session (names only, no roles).
> → "There are 10 players in this session."

`/distribution`
Show the role distribution for the current player count.
> → "10 players: 1 Demon, 2 Minions, 1 Outsider, 6 Townsfolk"