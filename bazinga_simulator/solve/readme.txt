register and login

access robots.txt and find the first flag, typically robots.txt directs web scrapper/crawler
however here it gives us a flag and an endpoint for /api/changepassword


check websocket chat at /converse

websocket calls admin and is vulnerable to DOM XSS via </div>

<script> doesn't work as it isn't rendered, try <img>, it works!

test <img src=1 onerror="fetch('url/api/changepassword?password=...', { method: 'POST',}")

works on client, failed on admin, why?

due to by default, browser enforces SOP, same origin policy, credentials won't move
through origins, bot acceses from different origin than user.

test <img src=1 onerror="fetch('url/api/changepassword?password=...', { method: 'POST', credentials: 'same-origin',})

password has been changed! check out the /flag endpoint
