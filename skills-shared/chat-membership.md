# Chat membership and workspace guidance

For a confirmed credit or plan restriction, stop new submissions and preserve accepted
task IDs. Verify the active workspace before giving billing guidance. If it is unknown,
refresh account access. For a team, give plain text only. Members contact the owner
about spending limits or insufficient credits. Owners manage member limits in team
settings and add funds when the team wallet cannot cover the request on the PixVerse main website.
Never show a personal catalogue, payment link or purchase control to a team.

For insufficient video credits, also compare one clip against the current spendable
balance using `./quality-policy.md`. A lower-cost option requires explicit agreement
and a fresh preflight. Never assume a different model is cheaper or switch workspaces.

For a confirmed restriction in a verified personal workspace on MCP, call the connected read-only
`explain_membership` once when available. Pass the original verified workspace ID and the exact supported rejection code,
or the observed preflight reason (`credits` or `plan`). Include the model and required
credits only when known. For a current-plan summary requested in chat or from the Studio
account menu, call the tool once with `preflight=overview` only if the current
connection’s tool schema explicitly lists or describes `overview` as supported.
If support is absent or unclear, answer directly in text using the verified personal
account state. Do not probe the tool or substitute a restriction reason.
If the requested video model is absent
from the verified platform catalog, pass its exact ID with `preflight=model_unavailable`
when the service supports that reason. A model outside the current plan is a separate
restriction. Let the card display the current benefits and plan details. Selecting
a suggested model prepares a chat draft for the user to review. If the tool or view
is unavailable, explain the verified account state in text. Never switch connections
or submit work to trigger a card. Authentication and delivery failures use their
own recovery paths. A card does not authorize generation, payment or quality fallback.
